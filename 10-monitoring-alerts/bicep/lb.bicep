// The lab 09 load balancer, plus one addition: an outbound rule.
//
//   pip-lb-web   the one public address customers use (zone-redundant)
//   fe-web       the load balancer's front door, holding that address
//   pool-web     the VMs that can receive traffic (NIC-based: each VM's
//                network card joins the pool, see web.bicep)
//   probe-http   asks each VM for "/" on port 80 every 5 seconds
//   rule-http    TCP 80 on the front door -> port 80 on healthy pool members
//   out-web      lets the VMs start connections to the internet (new here):
//                the monitoring agent must reach Azure Monitor over HTTPS

param location string = resourceGroup().location

var tags = {
  lab: '10-monitoring-alerts'
  owner: 'noble'
  autoDelete: 'true'
}

// Standard SKU in East US must be zonal or zone-redundant (lab 08 lesson).
resource pip 'Microsoft.Network/publicIPAddresses@2024-01-01' = {
  name: 'pip-lb-web'
  location: location
  tags: tags
  sku: { name: 'Standard', tier: 'Regional' }
  zones: [ '1', '2', '3' ]
  properties: {
    publicIPAllocationMethod: 'Static'
    publicIPAddressVersion: 'IPv4'
  }
}

var lbName = 'lb-web'
var lbId = resourceId('Microsoft.Network/loadBalancers', lbName)

resource lb 'Microsoft.Network/loadBalancers@2024-01-01' = {
  name: lbName
  location: location
  tags: tags
  sku: { name: 'Standard', tier: 'Regional' }
  properties: {
    frontendIPConfigurations: [
      {
        name: 'fe-web'
        properties: { publicIPAddress: { id: pip.id } }
      }
    ]
    backendAddressPools: [
      { name: 'pool-web' }
    ]
    probes: [
      {
        name: 'probe-http'
        properties: {
          // HTTP, not TCP: the page must answer 200 OK, not just the port be open
          protocol: 'Http'
          port: 80
          requestPath: '/'
          intervalInSeconds: 5
          // one failed probe takes a VM out, one good probe brings it back
          probeThreshold: 1
          numberOfProbes: 1
        }
      }
    ]
    loadBalancingRules: [
      {
        name: 'rule-http'
        properties: {
          frontendIPConfiguration: { id: '${lbId}/frontendIPConfigurations/fe-web' }
          backendAddressPool: { id: '${lbId}/backendAddressPools/pool-web' }
          probe: { id: '${lbId}/probes/probe-http' }
          protocol: 'Tcp'
          frontendPort: 80
          backendPort: 80
          // Default = the 5-tuple hash: source IP and port, destination IP and
          // port, protocol. No session persistence.
          loadDistribution: 'Default'
          idleTimeoutInMinutes: 4
          enableTcpReset: true
          enableFloatingIP: false
          // must be true: the outbound rule below uses the same public address
          disableOutboundSnat: true
        }
      }
    ]
    outboundRules: [
      {
        name: 'out-web'
        properties: {
          frontendIPConfigurations: [ { id: '${lbId}/frontendIPConfigurations/fe-web' } ]
          backendAddressPool: { id: '${lbId}/backendAddressPools/pool-web' }
          protocol: 'All'
          // connections each VM can hold open at once to one destination
          allocatedOutboundPorts: 1024
          idleTimeoutInMinutes: 4
          enableTcpReset: true
        }
      }
    ]
  }
}

// The public address is left out of the outputs on purpose. Read it into a
// variable instead: az network public-ip show -g rg-lab-monitor -n pip-lb-web
output backendPoolId string = '${lb.id}/backendAddressPools/pool-web'
