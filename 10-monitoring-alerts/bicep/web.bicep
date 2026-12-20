// One VNet, one web subnet with an NSG, and two identical web VMs in
// different availability zones. No public IPs: customers reach the VMs only
// through the load balancer (lb.bicep). Same design as lab 09, new addresses.
//
// Each VM serves a one-line page with its own name on port 80, so every
// request through the load balancer shows which VM answered.

param location string = resourceGroup().location

@description('SSH public key for azureuser.')
param adminPublicKey string

param adminUsername string = 'azureuser'

@description('Load balancer backend pool the NICs join.')
param backendPoolId string

var tags = {
  lab: '10-monitoring-alerts'
  owner: 'noble'
  autoDelete: 'true'
}

// zone: a different datacenter for each VM, so one zone failing leaves the other
var vms = [
  { name: 'vm-web-01', ip: '10.100.1.4', zone: '1' }
  { name: 'vm-web-02', ip: '10.100.1.5', zone: '2' }
]

// The load balancer keeps the customer's real address as the source, so the
// NSG must allow 80 from the Internet. The health probe comes from the
// AzureLoadBalancer service tag, which the default rule 65001 already allows.
resource nsg 'Microsoft.Network/networkSecurityGroups@2024-01-01' = {
  name: 'nsg-web'
  location: location
  tags: tags
  properties: {
    securityRules: [
      {
        name: 'allow-http-internet'
        properties: {
          description: 'Customers reach the website through the load balancer on port 80.'
          priority: 100
          direction: 'Inbound'
          access: 'Allow'
          protocol: 'Tcp'
          sourceAddressPrefix: 'Internet'
          sourcePortRange: '*'
          destinationAddressPrefix: '*'
          destinationPortRange: '80'
        }
      }
    ]
  }
}

resource vnet 'Microsoft.Network/virtualNetworks@2024-01-01' = {
  name: 'vnet-lab-monitor'
  location: location
  tags: tags
  properties: {
    addressSpace: { addressPrefixes: [ '10.100.0.0/16' ] }
    subnets: [
      {
        name: 'snet-web'
        properties: {
          addressPrefix: '10.100.1.0/24'
          defaultOutboundAccess: false
          networkSecurityGroup: { id: nsg.id }
        }
      }
    ]
  }
}

// A NIC-based pool is stored on the NIC, not on the load balancer: each
// ipconfig lists the pools it belongs to (the portal's "NicUpdate" steps).
// So the pool must be declared here too, or redeploying this file would
// quietly take both VMs out of the pool.
resource nics 'Microsoft.Network/networkInterfaces@2024-01-01' = [for vm in vms: {
  name: '${vm.name}-nic'
  location: location
  tags: tags
  properties: {
    ipConfigurations: [
      {
        name: 'ipconfig1'
        properties: {
          subnet: { id: vnet.properties.subnets[0].id }
          privateIPAllocationMethod: 'Static'
          privateIPAddress: vm.ip
          loadBalancerBackendAddressPools: [ { id: backendPoolId } ]
        }
      }
    ]
  }
}]

// Stopping lab-web.service is how the alert tests "break" a VM while it
// stays on: the probe fails, and the VM itself still looks healthy.
var cloudInit = [for vm in vms: format('''#cloud-config
write_files:
  - path: /srv/www/index.html
    content: |
      hello from {0} ({1}, zone {2})
  - path: /etc/systemd/system/lab-web.service
    content: |
      [Unit]
      Description=Lab 10 web page
      After=network-online.target
      [Service]
      ExecStart=/usr/bin/python3 -m http.server 80 --directory /srv/www
      Restart=always
      [Install]
      WantedBy=multi-user.target
runcmd:
  - systemctl daemon-reload
  - systemctl enable --now lab-web.service
''', vm.name, vm.ip, vm.zone)]

resource machines 'Microsoft.Compute/virtualMachines@2024-07-01' = [for (vm, i) in vms: {
  name: vm.name
  location: location
  tags: tags
  zones: [ vm.zone ]
  // Azure Monitor Agent signs in with this identity, so no key is stored
  identity: { type: 'SystemAssigned' }
  properties: {
    hardwareProfile: { vmSize: 'Standard_B2ats_v2' }
    securityProfile: {
      securityType: 'TrustedLaunch'
      uefiSettings: { secureBootEnabled: true, vTpmEnabled: true }
    }
    storageProfile: {
      imageReference: {
        publisher: 'canonical'
        offer: 'ubuntu-24_04-lts'
        sku: 'server'
        version: 'latest'
      }
      osDisk: {
        createOption: 'FromImage'
        managedDisk: { storageAccountType: 'StandardSSD_LRS' }
        deleteOption: 'Delete'
      }
    }
    osProfile: {
      computerName: vm.name
      adminUsername: adminUsername
      customData: base64(cloudInit[i])
      linuxConfiguration: {
        disablePasswordAuthentication: true
        ssh: {
          publicKeys: [
            {
              path: '/home/${adminUsername}/.ssh/authorized_keys'
              keyData: adminPublicKey
            }
          ]
        }
      }
    }
    networkProfile: {
      networkInterfaces: [ { id: nics[i].id, properties: { deleteOption: 'Delete' } } ]
    }
  }
}]

// Safety net: deallocate every night at 01:00 Chicago time.
resource shutdown 'Microsoft.DevTestLab/schedules@2018-09-15' = [for (vm, i) in vms: {
  name: 'shutdown-computevm-${vm.name}'
  location: location
  tags: tags
  properties: {
    status: 'Enabled'
    taskType: 'ComputeVmShutdownTask'
    dailyRecurrence: { time: '0100' }
    timeZoneId: 'Central Standard Time'
    notificationSettings: { status: 'Disabled' }
    targetResourceId: machines[i].id
  }
}]

output vms array = [for (vm, i) in vms: '${vm.name} ${vm.ip} zone ${vm.zone}']
