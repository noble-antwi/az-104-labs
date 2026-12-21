// Lab 10, rebuilt as code: the monitoring that was first built by hand in the
// portal. Deploys into the existing rg-lab-monitor, on top of the groundwork
// from main.bicep (the load balancer and the two web VMs).
//
//   action group  -> who is told, and how
//   metric alert  -> the load balancer's health probe, per backend VM (a state)
//   workspace     -> where the logs land
//   DCR + agent   -> what the VMs send (daemon syslog, Info and above)
//   log alert     -> "Stopped lab-web" in syslog, per computer (an event)
//
// Check against the portal build (from the 10-monitoring-alerts\bicep folder):
//   az deployment group what-if -g rg-lab-monitor -f monitoring.bicep `
//     -p alertEmail=<your address>

param location string = resourceGroup().location

@description('Where alert emails go. Passed at deploy time, never stored here.')
param alertEmail string

var tags = {
  lab: '10-monitoring-alerts'
  owner: 'noble'
  autoDelete: 'true'
}

var vmNames = [
  'vm-web-01'
  'vm-web-02'
]

resource lb 'Microsoft.Network/loadBalancers@2024-05-01' existing = {
  name: 'lb-web'
}

resource vms 'Microsoft.Compute/virtualMachines@2024-07-01' existing = [for name in vmNames: {
  name: name
}]

// ---------------------------------------------------------------- who is told

resource actionGroup 'Microsoft.Insights/actionGroups@2023-01-01' = {
  name: 'ag-lab-oncall'
  location: 'global' // any region can send the notification
  tags: tags
  properties: {
    groupShortName: 'lab-oncall' // 12 characters at most
    enabled: true
    emailReceivers: [
      {
        name: 'notify-noble'
        emailAddress: alertEmail
        useCommonAlertSchema: true
      }
    ]
  }
}

// ---------------------------------------------------- metric alert: a state

resource probeAlert 'Microsoft.Insights/metricAlerts@2018-03-01' = {
  name: 'alert-lb-probe-down'
  location: 'global'
  tags: tags
  properties: {
    description: 'A web VM stopped answering the load balancer health probe'
    severity: 1
    enabled: true
    scopes: [
      lb.id
    ]
    evaluationFrequency: 'PT1M' // check every minute
    windowSize: 'PT1M' // over the last minute (the portal default is 5)
    autoMitigate: true
    criteria: {
      'odata.type': 'Microsoft.Azure.Monitor.SingleResourceMultipleMetricCriteria'
      allOf: [
        {
          criterionType: 'StaticThresholdCriterion'
          name: 'probe-below-100'
          metricNamespace: 'Microsoft.Network/loadBalancers'
          metricName: 'DipAvailability' // "Health Probe Status" in the portal
          timeAggregation: 'Average'
          operator: 'LessThan'
          threshold: 100
          dimensions: [
            {
              name: 'BackendIPAddress' // one series per VM, so the alert names it
              operator: 'Include'
              values: [
                '*'
              ]
            }
          ]
        }
      ]
    }
    actions: [
      {
        actionGroupId: actionGroup.id
      }
    ]
  }
}

// ------------------------------------------------------------ the log pipeline

resource workspace 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: 'law-lab-monitor'
  location: location
  tags: tags
  properties: {
    sku: {
      name: 'PerGB2018' // pay per GB ingested
    }
    retentionInDays: 30
  }
}

resource dcr 'Microsoft.Insights/dataCollectionRules@2022-06-01' = {
  name: 'dcr-lab-syslog'
  location: location
  tags: tags
  kind: 'Linux'
  properties: {
    dataSources: {
      syslog: [
        {
          name: 'daemon-info'
          streams: [
            'Microsoft-Syslog'
          ]
          facilityNames: [
            'daemon' // services, including systemd's start/stop lines
          ]
          logLevels: [
            'Info'
            'Notice'
            'Warning'
            'Error'
            'Critical'
            'Alert'
            'Emergency'
          ]
        }
      ]
    }
    destinations: {
      logAnalytics: [
        {
          name: 'law'
          workspaceResourceId: workspace.id
        }
      ]
    }
    dataFlows: [
      {
        streams: [
          'Microsoft-Syslog'
        ]
        destinations: [
          'law'
        ]
      }
    ]
  }
}

// The portal installs the agent when a VM is added to a DCR; in code it is
// its own resource. It signs in with the VM's system-assigned identity.
resource agent 'Microsoft.Compute/virtualMachines/extensions@2024-07-01' = [for (name, i) in vmNames: {
  parent: vms[i]
  name: 'AzureMonitorLinuxAgent'
  location: location
  properties: {
    publisher: 'Microsoft.Azure.Monitor'
    type: 'AzureMonitorLinuxAgent'
    typeHandlerVersion: '1.6' // what the portal installed
    autoUpgradeMinorVersion: true
    enableAutomaticUpgrade: true
  }
}]

// Linking a VM to the DCR is what lets its agent send data.
resource dcrLink 'Microsoft.Insights/dataCollectionRuleAssociations@2022-06-01' = [for (name, i) in vmNames: {
  name: 'dcr-lab-syslog-association'
  scope: vms[i]
  properties: {
    dataCollectionRuleId: dcr.id
  }
  dependsOn: [
    agent
  ]
}]

// ------------------------------------------------------- log alert: an event

resource logAlert 'Microsoft.Insights/scheduledQueryRules@2023-12-01' = {
  name: 'alert-lab-web-stopped'
  location: location
  tags: tags
  kind: 'LogAlert'
  properties: {
    displayName: 'alert-lab-web-stopped'
    description: 'lab-web was stopped on a web VM (from syslog)'
    severity: 2
    enabled: true
    scopes: [
      resourceGroup().id // resource-context: logs about the resources in this group
    ]
    evaluationFrequency: 'PT1M'
    windowSize: 'PT5M'
    autoMitigate: true // without it, every run that finds the line raises a new alert
    criteria: {
      allOf: [
        {
          query: 'Syslog\n| where ProcessName == "systemd" and SyslogMessage has "Stopped lab-web"\n'
          timeAggregation: 'Count'
          operator: 'GreaterThan'
          threshold: 0
          dimensions: [
            {
              name: 'Computer'
              operator: 'Include'
              values: [
                '*'
              ]
            }
          ]
          failingPeriods: {
            numberOfEvaluationPeriods: 1
            minFailingPeriodsToAlert: 1
          }
        }
      ]
    }
    actions: {
      actionGroups: [
        actionGroup.id
      ]
    }
  }
  dependsOn: [
    dcrLink
  ]
}

output actionGroupId string = actionGroup.id
output workspaceId string = workspace.id
