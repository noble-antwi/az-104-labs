// The part of lab 08 that was first built by hand in the portal, as code:
// hub-to-spoke peering (two links per pair) and Bastion Basic with a
// zone-redundant public IP.
//
// Runs against the VNets that network.bicep already created (`existing`).
// AzureBastionSubnet itself is in network.bicep (withBastionSubnet).

param location string = resourceGroup().location

@description('Build Bastion and its public IP. About $0.19 an hour, so off unless needed.')
param deployBastion bool = false

@description('The "fix" from the lab: peer the two spokes directly so they can reach each other.')
param peerSpokesDirectly bool = false

var tags = {
  lab: '08-hub-spoke-bastion'
  owner: 'noble'
  autoDelete: 'true'
}

var spokes = [
  { short: 'branch', vnet: 'vnet-spoke-branch' }
  { short: 'treasury', vnet: 'vnet-spoke-treasury' }
]

resource hub 'Microsoft.Network/virtualNetworks@2024-01-01' existing = {
  name: 'vnet-hub'
}

resource spokeVnets 'Microsoft.Network/virtualNetworks@2024-01-01' existing = [for s in spokes: {
  name: s.vnet
}]

// Created by network.bicep (withBastionSubnet=true), so that redeploying the
// VNets never removes it.
resource bastionSubnet 'Microsoft.Network/virtualNetworks/subnets@2024-01-01' existing = {
  parent: hub
  name: 'AzureBastionSubnet'
}

// One peering = two links, one created on each VNet. Same settings as the
// portal: access on, forwarded traffic off, no gateway.
var linkSettings = {
  allowVirtualNetworkAccess: true
  allowForwardedTraffic: false
  allowGatewayTransit: false
  useRemoteGateways: false
}

// batchSize(1): a VNet accepts one change at a time, so the hub's links go in
// one after another.
@batchSize(1)
resource hubToSpoke 'Microsoft.Network/virtualNetworks/virtualNetworkPeerings@2024-01-01' = [for (s, i) in spokes: {
  parent: hub
  name: 'peer-hub-to-${s.short}'
  properties: union(linkSettings, { remoteVirtualNetwork: { id: spokeVnets[i].id } })
}]

resource spokeToHub 'Microsoft.Network/virtualNetworks/virtualNetworkPeerings@2024-01-01' = [for (s, i) in spokes: {
  parent: spokeVnets[i]
  name: 'peer-${s.short}-to-hub'
  properties: union(linkSettings, { remoteVirtualNetwork: { id: hub.id } })
}]

// The fix: branch and treasury peered directly (both links). spokes[1 - i]
// is "the other spoke".
resource spokeToSpoke 'Microsoft.Network/virtualNetworks/virtualNetworkPeerings@2024-01-01' = [for (s, i) in spokes: if (peerSpokesDirectly) {
  parent: spokeVnets[i]
  name: 'peer-${s.short}-to-${spokes[1 - i].short}'
  properties: union(linkSettings, { remoteVirtualNetwork: { id: spokeVnets[1 - i].id } })
  dependsOn: [ spokeToHub ]
}]

// East US has zones, so a Standard public IP must name them: "no zone" was
// refused the first time this was built by hand.
resource bastionIp 'Microsoft.Network/publicIPAddresses@2024-01-01' = if (deployBastion) {
  name: 'bas-hub-ip'
  location: location
  tags: tags
  sku: { name: 'Standard' }
  zones: [ '1', '2', '3' ]
  properties: { publicIPAllocationMethod: 'Static' }
}

// Basic is the cheapest tier that reaches VMs in peered VNets.
resource bastion 'Microsoft.Network/bastionHosts@2024-01-01' = if (deployBastion) {
  name: 'bas-hub'
  location: location
  tags: tags
  sku: { name: 'Basic' }
  zones: [ '1', '2', '3' ]
  properties: {
    ipConfigurations: [
      {
        name: 'ipconfig1'
        properties: {
          subnet: { id: bastionSubnet.id }
          publicIPAddress: { id: bastionIp.id }
        }
      }
    ]
  }
  dependsOn: [ hubToSpoke ]
}

output peerings array = [for (s, i) in spokes: 'vnet-hub <-> ${s.vnet}']
output bastion string = deployBastion ? 'bas-hub (Basic) in AzureBastionSubnet 10.80.1.0/26' : 'not deployed'
