// Lab 07 rebuild as code: creates rg-lab-3tier-iac and deploys the whole
// hand-built network into it (VNet, 3 subnets, 3 NSGs with their rules).
// VNets and NSGs are free, so this one costs nothing.
//
// Deploy (from the 07-three-tier-vnet\bicep folder):
//   az deployment sub create -l eastus -n lab07-network-iac -f network-iac.bicep

targetScope = 'subscription'

param location string = 'eastus'

resource rg 'Microsoft.Resources/resourceGroups@2024-03-01' = {
  name: 'rg-lab-3tier-iac'
  location: location
  tags: {
    lab: '07-three-tier-vnet'
    owner: 'noble'
    autoDelete: 'true'
  }
}

module network 'network.bicep' = {
  name: 'lab07-network'
  scope: rg
  params: { location: location }
}

output resourceGroup string = rg.name
output vnetName string = network.outputs.vnetName
