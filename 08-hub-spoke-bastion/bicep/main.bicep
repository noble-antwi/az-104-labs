// Lab 08 groundwork: the resource group, three VNets and one test VM in each
// spoke. VNets and VMs are familiar from labs 03 to 07, so they come from
// code. Peering and Bastion are the new part and are built by hand.
//
// Deploy (from the 08-hub-spoke-bastion\bicep folder):
//   az deployment sub create -l eastus -n lab08-base -f main.bicep `
//     -p adminPublicKey="$(Get-Content $HOME\.ssh\vm-lab-01.pub)"

targetScope = 'subscription'

param location string = 'eastus'

@description('SSH public key for azureuser. Read from your .pub file at deploy time, never stored here.')
param adminPublicKey string

resource rg 'Microsoft.Resources/resourceGroups@2024-03-01' = {
  name: 'rg-lab-hubspoke'
  location: location
  tags: {
    lab: '08-hub-spoke-bastion'
    owner: 'noble'
    autoDelete: 'true'
  }
}

module network 'network.bicep' = {
  name: 'lab08-network'
  scope: rg
  params: { location: location, adminPublicKey: adminPublicKey, withBastionSubnet: buildConnectivity }
}

// The hand-built part, as code (connectivity.bicep). Off by default so the
// base deploy stays the same as the lab's starting point.
//   ... -p buildConnectivity=true deployBastion=true
param buildConnectivity bool = false
param deployBastion bool = false
param peerSpokesDirectly bool = false

module connectivity 'connectivity.bicep' = if (buildConnectivity) {
  name: 'lab08-connectivity'
  scope: rg
  params: {
    location: location
    deployBastion: deployBastion
    peerSpokesDirectly: peerSpokesDirectly
  }
  dependsOn: [ network ]
}

output resourceGroup string = rg.name
output vms array = network.outputs.vms
