// Lab 09 groundwork: the resource group, a VNet with one web subnet and its
// NSG, and two web VMs in different availability zones. These are familiar
// from labs 03 to 08, so they come from code. The load balancer is the new
// part and is built by hand.
//
// Deploy the groundwork only (from the 09-load-balancer-failover\bicep folder):
//   az deployment sub create -l eastus -n lab09-base -f main.bicep `
//     -p adminPublicKey="$(Get-Content $HOME\.ssh\vm-lab-01.pub)"
//
// The whole lab, load balancer included (the "rebuild as code" step):
//   add  buildLoadBalancer=true  to the -p list

targetScope = 'subscription'

param location string = 'eastus'

@description('SSH public key for azureuser. Read from your .pub file at deploy time, never stored here.')
param adminPublicKey string

@description('Also build the load balancer and put both VMs in its pool.')
param buildLoadBalancer bool = false

resource rg 'Microsoft.Resources/resourceGroups@2024-03-01' = {
  name: 'rg-lab-lb'
  location: location
  tags: {
    lab: '09-load-balancer-failover'
    owner: 'noble'
    autoDelete: 'true'
  }
}

module lb 'lb.bicep' = if (buildLoadBalancer) {
  name: 'lab09-lb'
  scope: rg
  params: { location: location }
}

// The NICs join the pool, so the load balancer is built first.
module web 'web.bicep' = {
  name: 'lab09-web'
  scope: rg
  params: {
    location: location
    adminPublicKey: adminPublicKey
    backendPoolId: buildLoadBalancer ? lb!.outputs.backendPoolId : ''
  }
}

output resourceGroup string = rg.name
output vms array = web.outputs.vms
