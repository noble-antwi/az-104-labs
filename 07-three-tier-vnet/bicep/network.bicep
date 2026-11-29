// Lab 07 network, rebuilt as code: the part that was built by hand in the
// portal. One VNet, three /24 subnets, one NSG per subnet.
//
// Deployed by network-iac.bicep into its own resource group, so it can be
// compared side by side with the hand-built rg-lab-3tier.

param location string = resourceGroup().location
param prefix string = 'lab-3tier'

var tags = {
  lab: '07-three-tier-vnet'
  owner: 'noble'
  autoDelete: 'true'
}

var webPrefix = '10.70.1.0/24'
var appPrefix = '10.70.2.0/24'
var dbPrefix = '10.70.3.0/24'

// Shared final rule for the inner tiers. Without it, the default
// AllowVnetInBound (65000) lets every VM in the VNet in, on every port.
var denyVnet = {
  name: 'deny-vnet-inbound'
  properties: {
    description: 'Blocks all other VNet traffic. Overrides the default AllowVnetInBound (65000).'
    priority: 4000
    direction: 'Inbound'
    access: 'Deny'
    protocol: '*'
    sourceAddressPrefix: 'VirtualNetwork'
    sourcePortRange: '*'
    destinationAddressPrefix: '*'
    destinationPortRange: '*'
  }
}

// Builds one Allow/TCP inbound rule. Source port is always '*': the client
// picks a random one. The service port is the destination port.
func allowTcp(name string, description string, priority int, source string, port string) object => {
  name: name
  properties: {
    description: description
    priority: priority
    direction: 'Inbound'
    access: 'Allow'
    protocol: 'Tcp'
    sourceAddressPrefix: source
    sourcePortRange: '*'
    destinationAddressPrefix: '*'
    destinationPortRange: port
  }
}

resource nsgWeb 'Microsoft.Network/networkSecurityGroups@2024-01-01' = {
  name: 'nsg-web-iac'
  location: location
  tags: tags
  properties: {
    securityRules: [
      // sshSourceAddress: your home IP as a /32. Kept out of the repo.
      allowTcp('allow-ssh-from-my-ip', 'SSH from my home IP only. The single admin entry point into the VNet.', 100, sshSourceAddress, '22')
      allowTcp('allow-http-from-internet', 'Public web traffic on port 80 from anywhere on the internet.', 110, 'Internet', '80')
    ]
  }
}

resource nsgApp 'Microsoft.Network/networkSecurityGroups@2024-01-01' = {
  name: 'nsg-app-iac'
  location: location
  tags: tags
  properties: {
    securityRules: [
      allowTcp('allow-8080-from-web', 'App tier accepts its service port 8080 only from the web subnet.', 100, webPrefix, '8080')
      allowTcp('allow-ssh-from-web', 'SSH jump: admins reach app VMs only through vm-web-01.', 110, webPrefix, '22')
      denyVnet
    ]
  }
}

resource nsgDb 'Microsoft.Network/networkSecurityGroups@2024-01-01' = {
  name: 'nsg-db-iac'
  location: location
  tags: tags
  properties: {
    securityRules: [
      allowTcp('allow-5432-from-app', 'Database port 5432 accepts connections only from the app subnet.', 100, appPrefix, '5432')
      allowTcp('allow-ssh-from-web', 'SSH jump: admins reach the db VM only through vm-web-01.', 110, webPrefix, '22')
      denyVnet
    ]
  }
}

@description('Source allowed to SSH into the web tier, as a /32. Defaults to a documentation address that matches nobody.')
param sshSourceAddress string = '203.0.113.10/32'

// The NSG link lives on the subnet. defaultOutboundAccess: false is the
// portal's "private subnet" box: no internet egress without a public IP or NAT.
resource vnet 'Microsoft.Network/virtualNetworks@2024-01-01' = {
  name: 'vnet-${prefix}-iac'
  location: location
  tags: tags
  properties: {
    addressSpace: { addressPrefixes: [ '10.70.0.0/16' ] }
    subnets: [
      {
        name: 'snet-web'
        properties: { addressPrefix: webPrefix, defaultOutboundAccess: false, networkSecurityGroup: { id: nsgWeb.id } }
      }
      {
        name: 'snet-app'
        properties: { addressPrefix: appPrefix, defaultOutboundAccess: false, networkSecurityGroup: { id: nsgApp.id } }
      }
      {
        name: 'snet-db'
        properties: { addressPrefix: dbPrefix, defaultOutboundAccess: false, networkSecurityGroup: { id: nsgDb.id } }
      }
    ]
  }
}

output vnetName string = vnet.name
