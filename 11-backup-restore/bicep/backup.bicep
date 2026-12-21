// Lab 11, rebuilt as code: the protection that was built by hand in the
// portal. The vault, the Enhanced policy, and vm-ledger-01 enrolled in it.
//
// Deploy into the groundwork resource group (from the bicep folder):
//   az deployment group what-if -g rg-lab-backup -f backup.bicep
//
// Not in here, on purpose: the backups and restores themselves. Those are
// actions ("back up now", "restore"), not resources, so they belong in a
// runbook or pipeline step, not a template.

param location string = resourceGroup().location

@description('The VM to protect. It must already exist (main.bicep builds it).')
param vmName string = 'vm-ledger-01'

var tags = {
  lab: '11-backup-restore'
  owner: 'noble'
  autoDelete: 'true'
}

resource vm 'Microsoft.Compute/virtualMachines@2024-07-01' existing = {
  name: vmName
}

resource vault 'Microsoft.RecoveryServices/vaults@2024-04-01' = {
  name: 'rsv-lab-backup'
  location: location
  tags: tags
  sku: { name: 'RS0', tier: 'Standard' }
  properties: {
    publicNetworkAccess: 'Enabled'
    // LRS is cheaper and enough for a lab; a bank would keep GRS. It locks
    // once the first item is protected, so it has to be right at creation.
    redundancySettings: {
      standardTierStorageRedundancy: 'LocallyRedundant'
      crossRegionRestore: 'Disabled'
    }
    // The portal default: a recovery point may be restored into another
    // subscription. Declared so a redeploy does not quietly change it.
    restoreSettings: {
      crossSubscriptionRestoreSettings: { crossSubscriptionRestoreState: 'Enabled' }
    }
    securitySettings: {
      // The portal created the vault with always-on soft delete, which can
      // never be turned off. Declaring it here keeps the template honest:
      // deleted backups stay recoverable for 14 days, and the vault cannot
      // be deleted until they are purged.
      softDeleteSettings: {
        softDeleteState: 'AlwaysON'
        enhancedSecurityState: 'AlwaysON'
        softDeleteRetentionPeriodInDays: 14
      }
      immutabilitySettings: { state: 'Disabled' }
    }
  }
}

// Enhanced (policyType V2) is the only kind that protects a Trusted Launch VM.
resource policy 'Microsoft.RecoveryServices/vaults/backupPolicies@2024-04-01' = {
  parent: vault
  name: 'pol-ledger-enhanced'
  properties: {
    backupManagementType: 'AzureIaasVM'
    policyType: 'V2'
    timeZone: 'Central America Standard Time'
    // Snapshots kept 2 days, in a resource group of their own outside this one
    instantRpRetentionRangeInDays: 2
    instantRPDetails: { azureBackupRGNamePrefix: 'rg-lab-backup-snaps' }
    schedulePolicy: {
      schedulePolicyType: 'SimpleSchedulePolicyV2'
      scheduleRunFrequency: 'Daily'
      dailySchedule: { scheduleRunTimes: [ '2026-12-21T23:00:00Z' ] }
    }
    retentionPolicy: {
      retentionPolicyType: 'LongTermRetentionPolicy'
      dailySchedule: {
        retentionTimes: [ '2026-12-21T23:00:00Z' ]
        retentionDuration: { count: 15, durationType: 'Days' }
      }
    }
  }
}

// Enrolling the VM. The long name is how Azure Backup addresses a VM:
// fabric "Azure", a container for the VM, then the item inside it.
var container = 'iaasvmcontainer;iaasvmcontainerv2;${resourceGroup().name};${vmName}'
var item = 'vm;iaasvmcontainerv2;${resourceGroup().name};${vmName}'

resource protectedVm 'Microsoft.RecoveryServices/vaults/backupFabrics/protectionContainers/protectedItems@2024-04-01' = {
  name: '${vault.name}/Azure/${container}/${item}'
  properties: {
    protectedItemType: 'Microsoft.Compute/virtualMachines'
    policyId: policy.id
    sourceResourceId: vm.id
  }
}
