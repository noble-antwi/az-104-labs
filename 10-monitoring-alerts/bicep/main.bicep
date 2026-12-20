// Lab 10 groundwork: the finished lab 09 website (two web VMs in different
// zones behind a public load balancer), so there is something to watch.
// The new part, built by hand in the portal, is the monitoring: action group,
// metric alert, Log Analytics workspace and log alert.
//
// Deploy (from the 10-monitoring-alerts\bicep folder):
//   az deployment sub create -l eastus -n lab10-base -f main.bicep `
//     -p adminPublicKey="$(Get-Content $HOME\.ssh\vm-lab-01.pub)"

targetScope = 'subscription'

param location string = 'eastus'

@description('SSH public key for azureuser. Read from your .pub file at deploy time, never stored here.')
param adminPublicKey string

resource rg 'Microsoft.Resources/resourceGroups@2024-03-01' = {
  name: 'rg-lab-monitor'
  location: location
  tags: {
    lab: '10-monitoring-alerts'
    owner: 'noble'
    autoDelete: 'true'
  }
}

module lb 'lb.bicep' = {
  name: 'lab10-lb'
  scope: rg
  params: { location: location }
}

// The NICs join the pool, so the load balancer is built first.
module web 'web.bicep' = {
  name: 'lab10-web'
  scope: rg
  params: {
    location: location
    adminPublicKey: adminPublicKey
    backendPoolId: lb.outputs.backendPoolId
  }
}

output resourceGroup string = rg.name
output vms array = web.outputs.vms
