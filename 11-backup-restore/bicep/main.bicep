// Lab 11 groundwork: one Linux VM holding a small "ledger" of data worth
// protecting, plus a staging storage account that a full-VM restore needs.
// The new part, built by hand in the portal, is the protection: the Recovery
// Services vault, the backup policy, a backup, and the restores.
//
// Deploy (from the 11-backup-restore\bicep folder):
//   az deployment sub create -l eastus -n lab11-base -f main.bicep `
//     -p adminPublicKey="$(Get-Content $HOME\.ssh\vm-lab-01.pub)" `
//        homeIp="$((Invoke-RestMethod https://api.ipify.org))/32"

targetScope = 'subscription'

param location string = 'eastus'

@description('SSH public key for azureuser. Read from your .pub file at deploy time, never stored here.')
param adminPublicKey string

@description('Your public IP as a /32: the only address allowed to SSH in. Passed at deploy time, never stored here.')
param homeIp string

resource rg 'Microsoft.Resources/resourceGroups@2024-03-01' = {
  name: 'rg-lab-backup'
  location: location
  tags: {
    lab: '11-backup-restore'
    owner: 'noble'
    autoDelete: 'true'
  }
}

module vm 'vm.bicep' = {
  name: 'lab11-vm'
  scope: rg
  params: {
    location: location
    adminPublicKey: adminPublicKey
    homeIp: homeIp
  }
}

output resourceGroup string = rg.name
output vmPublicIp string = vm.outputs.publicIp
output stagingAccount string = vm.outputs.stagingAccount
