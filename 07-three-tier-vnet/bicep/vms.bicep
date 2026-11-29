// Lab 07 test VMs: four small Linux VMs dropped into the subnets that were
// built by hand in the portal (vnet-lab-3tier, snet-web/app/db, NSGs on the
// subnets). VMs are familiar groundwork from labs 03 and 06, so they come
// from code; the network is the new part and was built by hand.
//
// Each VM runs a tiny Python web server on its tier's port, so a plain
// `curl` from another VM proves whether the NSGs let the traffic through.
// Python 3 ships with Ubuntu, so nothing is downloaded: app and db sit in
// private subnets with no outbound internet.
//
// Deploy (run from the 07-three-tier-vnet\bicep folder):
//   az deployment group create -g rg-lab-3tier -n lab07-vms -f vms.bicep `
//     -p adminPublicKey="$(Get-Content $HOME\.ssh\vm-lab-01.pub)"

param location string = resourceGroup().location

@description('SSH public key for azureuser. Read from your .pub file at deploy time, never stored here.')
param adminPublicKey string

param adminUsername string = 'azureuser'

param vnetName string = 'vnet-lab-3tier'

// Quota note: the B-series v2 AMD family (Basv2) allows 4 vCPU in this
// subscription, so two VMs use B2ats_v2 and two use D2ls_v6 (Dlsv6 quota 10).
var vms = [
  { name: 'vm-web-01', subnet: 'snet-web', ip: '10.70.1.4', size: 'Standard_B2ats_v2', port: 80, publicIp: true, tier: 'web' }
  { name: 'vm-app-01', subnet: 'snet-app', ip: '10.70.2.4', size: 'Standard_B2ats_v2', port: 8080, publicIp: false, tier: 'app' }
  { name: 'vm-app-02', subnet: 'snet-app', ip: '10.70.2.5', size: 'Standard_D2ls_v6', port: 8080, publicIp: false, tier: 'app' }
  { name: 'vm-db-01', subnet: 'snet-db', ip: '10.70.3.4', size: 'Standard_D2ls_v6', port: 5432, publicIp: false, tier: 'db' }
]

var tags = {
  lab: '07-three-tier-vnet'
  owner: 'noble'
  autoDelete: 'true'
}

// The network already exists (built in the portal). `existing` means
// "look it up, do not create or change it".
resource vnet 'Microsoft.Network/virtualNetworks@2024-01-01' existing = {
  name: vnetName
}

resource subnets 'Microsoft.Network/virtualNetworks/subnets@2024-01-01' existing = [for vm in vms: {
  parent: vnet
  name: vm.subnet
}]

// Only the web VM gets a public IP. Everything else is reached through it.
resource pip 'Microsoft.Network/publicIPAddresses@2024-01-01' = {
  name: 'vm-web-01-ip'
  location: location
  tags: tags
  sku: { name: 'Standard' }
  properties: { publicIPAllocationMethod: 'Static' }
}

// No NSG on the NICs on purpose: the subnet NSGs do all the filtering.
resource nics 'Microsoft.Network/networkInterfaces@2024-01-01' = [for (vm, i) in vms: {
  name: '${vm.name}-nic'
  location: location
  tags: tags
  properties: {
    ipConfigurations: [
      {
        name: 'ipconfig1'
        properties: {
          subnet: { id: subnets[i].id }
          privateIPAllocationMethod: 'Static'
          privateIPAddress: vm.ip
          publicIPAddress: vm.publicIp ? { id: pip.id } : null
        }
      }
    ]
  }
}]

// Multi-line strings cannot use ${}, so format() fills {0} {1} {2}.
// cloud-init: write a one-line page naming the VM, then run Python's built-in
// web server on the tier's port as a systemd service (restarts on reboot).
var cloudInit = [for vm in vms: format('''#cloud-config
write_files:
  - path: /srv/www/index.html
    content: |
      hello from {0} ({1} tier) on port {2}
  - path: /etc/systemd/system/lab-listener.service
    content: |
      [Unit]
      Description=Lab 07 test listener
      After=network-online.target
      [Service]
      ExecStart=/usr/bin/python3 -m http.server {2} --directory /srv/www
      Restart=always
      [Install]
      WantedBy=multi-user.target
runcmd:
  - systemctl daemon-reload
  - systemctl enable --now lab-listener.service
''', vm.name, vm.tier, vm.port)]

resource machines 'Microsoft.Compute/virtualMachines@2024-07-01' = [for (vm, i) in vms: {
  name: vm.name
  location: location
  tags: union(tags, { tier: vm.tier })
  properties: {
    hardwareProfile: { vmSize: vm.size }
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

output webPublicIp string = pip.properties.ipAddress
output sshWeb string = 'ssh -i $HOME\\.ssh\\vm-lab-01 ${adminUsername}@${pip.properties.ipAddress}'
