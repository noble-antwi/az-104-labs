// Three VNets that do not overlap (peering refuses overlapping ranges), and
// one small Linux VM in each spoke. No public IPs anywhere: the VMs are
// reached through Azure Bastion in the hub once it is built by hand.
//
// The hub starts with one empty subnet. AzureBastionSubnet is added in the
// portal as part of building Bastion.

param location string = resourceGroup().location

@description('SSH public key for azureuser.')
param adminPublicKey string

param adminUsername string = 'azureuser'

@description('Add AzureBastionSubnet to the hub. Lives here, not in connectivity.bicep, so a redeploy of this file never removes it.')
param withBastionSubnet bool = false

// Bastion only goes into a subnet with exactly this name, /26 or larger.
var bastionSubnet = [
  { name: 'AzureBastionSubnet', properties: { addressPrefix: '10.80.1.0/26' } }
]

var tags = {
  lab: '08-hub-spoke-bastion'
  owner: 'noble'
  autoDelete: 'true'
}

var vnets = [
  { name: 'vnet-hub', range: '10.80.0.0/16', subnet: 'snet-shared', subnetRange: '10.80.0.0/24' }
  { name: 'vnet-spoke-branch', range: '10.81.0.0/16', subnet: 'snet-workload', subnetRange: '10.81.1.0/24' }
  { name: 'vnet-spoke-treasury', range: '10.82.0.0/16', subnet: 'snet-workload', subnetRange: '10.82.1.0/24' }
]

// index into vnets, fixed private IP
var vms = [
  { name: 'vm-branch-01', vnet: 1, ip: '10.81.1.4' }
  { name: 'vm-treasury-01', vnet: 2, ip: '10.82.1.4' }
]

resource vnet 'Microsoft.Network/virtualNetworks@2024-01-01' = [for (v, i) in vnets: {
  name: v.name
  location: location
  tags: tags
  properties: {
    addressSpace: { addressPrefixes: [ v.range ] }
    subnets: concat([
      {
        name: v.subnet
        properties: { addressPrefix: v.subnetRange, defaultOutboundAccess: false }
      }
    ], (i == 0 && withBastionSubnet) ? bastionSubnet : [])
  }
}]

resource nics 'Microsoft.Network/networkInterfaces@2024-01-01' = [for vm in vms: {
  name: '${vm.name}-nic'
  location: location
  tags: tags
  properties: {
    ipConfigurations: [
      {
        name: 'ipconfig1'
        properties: {
          subnet: { id: vnet[vm.vnet].properties.subnets[0].id }
          privateIPAllocationMethod: 'Static'
          privateIPAddress: vm.ip
        }
      }
    ]
  }
}]

// Same listener as lab 07: a one-line page on port 8080, so a curl from the
// other spoke proves whether traffic gets through.
var cloudInit = [for vm in vms: format('''#cloud-config
write_files:
  - path: /srv/www/index.html
    content: |
      hello from {0} ({1})
  - path: /etc/systemd/system/lab-listener.service
    content: |
      [Unit]
      Description=Lab 08 test listener
      After=network-online.target
      [Service]
      ExecStart=/usr/bin/python3 -m http.server 8080 --directory /srv/www
      Restart=always
      [Install]
      WantedBy=multi-user.target
runcmd:
  - systemctl daemon-reload
  - systemctl enable --now lab-listener.service
''', vm.name, vm.ip)]

resource machines 'Microsoft.Compute/virtualMachines@2024-07-01' = [for (vm, i) in vms: {
  name: vm.name
  location: location
  tags: tags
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

output vms array = [for (vm, i) in vms: '${vm.name} ${vm.ip}']
