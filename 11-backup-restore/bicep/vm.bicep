// One VNet, one subnet with an NSG that lets only your own IP in on SSH, and
// one VM, vm-ledger-01, that holds the data the lab protects.
//
// cloud-init writes /srv/ledger: a small CSV of payments and a SHA-256
// checksum of it, so a restored copy can be proved byte-for-byte identical.
//
// The file-level restore mounts a recovery point on a machine through a
// script you run on it over SSH, which is why this VM has a public IP.

param location string = resourceGroup().location

@description('SSH public key for azureuser.')
param adminPublicKey string

param adminUsername string = 'azureuser'

@description('The only address allowed to SSH in, as a /32.')
param homeIp string

var tags = {
  lab: '11-backup-restore'
  owner: 'noble'
  autoDelete: 'true'
}

resource nsg 'Microsoft.Network/networkSecurityGroups@2024-01-01' = {
  name: 'nsg-ledger'
  location: location
  tags: tags
  properties: {
    securityRules: [
      {
        name: 'allow-ssh-home'
        properties: {
          description: 'SSH from the lab owner only.'
          priority: 100
          direction: 'Inbound'
          access: 'Allow'
          protocol: 'Tcp'
          sourceAddressPrefix: homeIp
          sourcePortRange: '*'
          destinationAddressPrefix: '*'
          destinationPortRange: '22'
        }
      }
    ]
  }
}

resource vnet 'Microsoft.Network/virtualNetworks@2024-01-01' = {
  name: 'vnet-lab-backup'
  location: location
  tags: tags
  properties: {
    addressSpace: { addressPrefixes: [ '10.110.0.0/16' ] }
    subnets: [
      {
        name: 'snet-app'
        properties: {
          addressPrefix: '10.110.1.0/24'
          networkSecurityGroup: { id: nsg.id }
        }
      }
    ]
  }
}

resource pip 'Microsoft.Network/publicIPAddresses@2024-01-01' = {
  name: 'pip-ledger-01'
  location: location
  tags: tags
  sku: { name: 'Standard' }
  zones: [ '1', '2', '3' ]
  properties: { publicIPAllocationMethod: 'Static' }
}

resource nic 'Microsoft.Network/networkInterfaces@2024-01-01' = {
  name: 'vm-ledger-01-nic'
  location: location
  tags: tags
  properties: {
    ipConfigurations: [
      {
        name: 'ipconfig1'
        properties: {
          subnet: { id: vnet.properties.subnets[0].id }
          privateIPAllocationMethod: 'Static'
          privateIPAddress: '10.110.1.4'
          publicIPAddress: { id: pip.id }
        }
      }
    ]
  }
}

// The data to protect. ledger.sha256 is written once at first boot, so after
// a restore `sha256sum -c` proves the file is exactly what was backed up.
var cloudInit = '''#cloud-config
write_files:
  - path: /srv/ledger/payments.csv
    content: |
      id,date,payee,amount_usd
      1001,2026-12-01,Accra Office Rent,4200.00
      1002,2026-12-03,Kumasi Branch Payroll,18750.50
      1003,2026-12-07,Cloud Services,312.40
      1004,2026-12-12,Takoradi Branch Payroll,16420.00
      1005,2026-12-15,Insurance Premium,980.75
  - path: /srv/ledger/README
    content: |
      Biira Bank lab ledger. Fictional data for the Azure backup lab.
runcmd:
  - cd /srv/ledger && sha256sum payments.csv > payments.sha256
'''

resource vm 'Microsoft.Compute/virtualMachines@2024-07-01' = {
  name: 'vm-ledger-01'
  location: location
  tags: tags
  zones: [ '1' ]
  properties: {
    hardwareProfile: { vmSize: 'Standard_B2ats_v2' }
    // Trusted Launch, as in every lab so far. Azure Backup protects it only
    // with the Enhanced policy, which the portal will point out.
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
      computerName: 'vm-ledger-01'
      adminUsername: adminUsername
      customData: base64(cloudInit)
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
      networkInterfaces: [ { id: nic.id, properties: { deleteOption: 'Delete' } } ]
    }
  }
}

// A full-VM restore to a new VM copies the disks through a storage account in
// the same region: the "staging location". Nothing else uses it.
resource staging 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: 'stlabbkp${uniqueString(resourceGroup().id)}'
  location: location
  tags: tags
  sku: { name: 'Standard_LRS' }
  kind: 'StorageV2'
  properties: {
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
    supportsHttpsTrafficOnly: true
  }
}

// Safety net: deallocate every night at 01:00 Chicago time.
resource shutdown 'Microsoft.DevTestLab/schedules@2018-09-15' = {
  name: 'shutdown-computevm-vm-ledger-01'
  location: location
  tags: tags
  properties: {
    status: 'Enabled'
    taskType: 'ComputeVmShutdownTask'
    dailyRecurrence: { time: '0100' }
    timeZoneId: 'Central Standard Time'
    notificationSettings: { status: 'Disabled' }
    targetResourceId: vm.id
  }
}

output publicIp string = pip.properties.ipAddress
output stagingAccount string = staging.name
