# Monitoring and alerting

> **Intent:** Raise metric and log alerts with action groups: how fast does an alert really fire, and what noise does it bring?

> **Status:** in progress (20 Dec 2026). Groundwork deployed from Bicep; action group and metric alert built in the portal and tested (fire and resolve). Still to do: Log Analytics workspace and a log alert, the noise test, the Bicep rebuild, teardown.

> **Method:** the website (VNet, NSG, two VMs, load balancer) is the finished lab 09, so it came from Bicep. The monitoring is the new part, so it is built by hand first.

*Figures 10.1 and 10.2 (the animation and the architecture diagram) are added when the lab is finished.*

## What this lab is

Lab 09 ended with the load balancer quietly working around a broken VM: the
website stayed up, and nobody was told. A VM whose web service has stopped
still shows **Running** in Azure, so its own status gives nothing away.

This lab adds the part that tells a person. An **alert rule** watches a signal
and, when it crosses a line, calls an **action group** that sends the email.
The question is how long that takes, measured against the 4 seconds the load
balancer needed in lab 09.

## Questions

1. From the moment a web service stops, how long until the alert email arrives?
2. When the service comes back, does the "resolved" email come faster, slower or the same?
3. (Still to test) What does a log alert add, and what noise comes with a more sensitive rule?

### Predictions (written before testing)

1. About 1 minute, since the rule checks every minute.
2. Slower than the fired email.

## Key ideas, from zero

- **Azure Monitor** is Azure's one service for collecting metrics, logs and the
  activity log, and acting on them. The AWS counterpart is CloudWatch, with
  CloudTrail for the activity log.
- **Metrics** are numbers sampled about once a minute and stored for 93 days,
  free for platform metrics. **Logs** are detailed records queried with KQL in a
  Log Analytics workspace.
- **An alert rule** says *what* to watch and *when* it is a problem. **An action
  group** says *who* is told and *how* (email, SMS, push, voice, webhook, Logic
  App, runbook). Many rules can share one group, the way many CloudWatch alarms
  share one SNS topic.
- **Resource providers:** every resource type comes from a provider namespace,
  and a subscription must be registered for it first. Action groups and alert
  rules come from `microsoft.insights`, fired alerts from
  `Microsoft.AlertsManagement`.
- **Static vs dynamic thresholds:** static is a fixed line you choose; dynamic
  learns the normal pattern from history (it needs about 3 days). Health probe
  status has a fixed meaning, 100 = healthy, so it gets a static line.
- **Split by dimension** turns one rule into one series per value, here per
  backend VM, so the alert names the VM that failed.

## What gets built

| Resource | Settings | Built with |
|---|---|---|
| `rg-lab-monitor` | East US | Bicep |
| `vnet-lab-monitor`, `snet-web`, `nsg-web` | `10.100.0.0/16`, `10.100.1.0/24`, allow 80 from Internet | Bicep |
| `vm-web-01`, `vm-web-02` | `10.100.1.4` zone 1, `10.100.1.5` zone 2, B2ats_v2, Ubuntu 24.04, no public IP, system-assigned identity, `lab-web.service` on 80 | Bicep (cloud-init) |
| `lb-web`, `pip-lb-web` | lab 09's load balancer, plus outbound rule `out-web` so the VMs can reach Azure Monitor | Bicep |
| `ag-lab-oncall` | Global, display name `lab-oncall`, one email, common alert schema | Portal |
| `alert-lb-probe-down` | Health Probe Status, Average, less than 100, split by Backend IP Address, every 1 min over 1 min, Sev 1, auto-resolve | Portal |

## Build it

### 1. The website (Bicep)

From `10-monitoring-alerts\bicep`:

```powershell
az deployment sub create -l eastus -n lab10-base -f main.bicep -p adminPublicKey="$(Get-Content $HOME\.ssh\vm-lab-01.pub)"
```

`Succeeded`, and the site answered through the load balancer (Figure 10.3).

![curl through the load balancer answered by vm-web-02](screenshots/10-01-groundwork-curl.png)

*Figure 10.3: The groundwork works: a request through the load balancer is answered by vm-web-02.*

Neither VM has a public IP of its own (Figure 10.4). The VM list still shows
one, the load balancer's (Figure 10.5): it is the address the VMs use on the way
*out*, through the outbound rule. The VM page shows only an address attached to
the VM's own network card.

![vm-web-01 overview with no public IP](screenshots/10-02-vm-no-public-ip.png)

*Figure 10.4: vm-web-01 has a private address only.*

![The VM list showing the load balancer's address for both VMs](screenshots/10-03-vm-list-lb-ip.png)

*Figure 10.5: The VM list shows the same public address for both VMs: the load balancer's outbound address (blurred).*

### 2. Register the monitoring providers

The first try at the action group failed: the subscription was not registered
for `microsoft.insights` (Figure 10.6). Registering it, and
`Microsoft.AlertsManagement` for the next step, fixed it (Figure 10.7).
Registering is free and creates nothing.

```powershell
az provider register --namespace microsoft.insights --wait
az provider register --namespace Microsoft.AlertsManagement --wait
```

![Failed to create action group: subscription not registered for microsoft.insights](screenshots/10-04-provider-not-registered.png)

*Figure 10.6: "The subscription is not registered to use namespace 'microsoft.insights'."*

![Both providers Registered](screenshots/10-05-provider-registered.png)

*Figure 10.7: Both providers registered.*

### 3. The action group (portal)

Monitor > Alerts > Action groups > Create. Region **Global** means any Azure
region can send the notification, so a regional outage does not silence it
(Figure 10.8). One email receiver, with the **common alert schema** on, so
every alert type sends the same layout (Figure 10.9).

![Action group basics](screenshots/10-06-action-group-basics.png)

*Figure 10.8: Basics: `rg-lab-monitor`, Global, `ag-lab-oncall`, display name `lab-oncall` (12 characters at most).*

![Email receiver with the common alert schema on](screenshots/10-07-action-group-email.png)

*Figure 10.9: One email receiver (blurred), common alert schema on.*

Azure emailed straight away: "you have been added to lab-oncall". The receiver
shows **Verified** (Figure 10.10). The email lets a person know they are on an
alert list, and unsubscribe.

![Action group overview with the email verified](screenshots/10-08-action-group-verified.png)

*Figure 10.10: `ag-lab-oncall` created, email receiver verified.*

### 4. The metric alert (portal)

Monitor > Alerts > Create > Alert rule. Scope: the load balancer, not the
subscription (Figure 10.11).

![Scope set to lb-web](screenshots/10-09-alert-scope.png)

*Figure 10.11: Scope: `lb-web`.*

Condition: Health Probe Status, static, Average, less than **100** (the portal
suggested 90), split by **Backend IP Address** with all future values (Figure
10.12). Splitting makes two series, one per VM, so the price shown went from
$0.10 to $0.20 a month. Check every 1 minute; the lookback defaulted to 5
minutes and was set to **1 minute** (Figure 10.13).

![Condition: Health Probe Status less than 100, split by Backend IP Address](screenshots/10-10-alert-condition.png)

*Figure 10.12: The condition, split by backend VM.*

![Split by dimension and evaluation settings](screenshots/10-11-alert-evaluation.png)

*Figure 10.13: Evaluation, shown before the lookback was changed from 5 minutes to 1.*

![Action group attached to the rule](screenshots/10-12-alert-actions.png)

*Figure 10.14: Actions: `ag-lab-oncall`. Details: Sev 1, `alert-lb-probe-down`, auto-resolve on.*

## Test it

### Fire: stop the website on vm-web-01

The VMs have no public IP, so the break goes in through Run Command, which
reaches the VM through the Azure VM agent:

```powershell
az vm run-command invoke -g rg-lab-monitor -n vm-web-01 --command-id RunShellScript --scripts "date -u +%H:%M:%S; systemctl stop lab-web; systemctl is-active lab-web" --query "value[0].message" -o tsv
```

![lab-web stopped at 22:15:52 UTC](screenshots/10-13-stop-lab-web.png)

*Figure 10.15: lab-web stopped at 22:15:52 UTC.*

The VM still reports **Running** (Figure 10.16): only one program inside it
stopped. That is the failure this lab is about, invisible in the VM's own
status.

![vm-web-01 still Running](screenshots/10-14-vm-still-running.png)

*Figure 10.16: After the break, both VMs still show Running.*

The alert fired at 22:18:21 UTC, naming `10.100.1.4` (Figures 10.17 and 10.18),
and the email arrived the same minute (Figure 10.19).

![Alert list with alert-lb-probe-down fired](screenshots/10-15-alert-fired-list.png)

*Figure 10.17: `alert-lb-probe-down` fired, Sev 1 on `lb-web`.*

![Why did this alert fire: 10.100.1.4 at 66.67](screenshots/10-16-alert-fired-detail.png)

*Figure 10.18: The alert names the failed VM, `10.100.1.4`, and the first value below the line (66.67).*

![The Fired email](screenshots/10-17-fired-email.png)

*Figure 10.19: The Fired email, in the common alert schema.*

### Resolve: start it again

The same Run Command with `systemctl start`, accepted at 22:27:44 and finished
22:27:55 UTC. The Resolved email came at 22:33:14 (Figure 10.20). The alert
chart shows the full outage (Figure 10.21), and the load balancer's own metric
chart shows vm-web-01 dropping to 0 and coming back (Figure 10.22).

![The Resolved email](screenshots/10-18-resolved-email.png)

*Figure 10.20: The Resolved email, 22:33:14 UTC.*

![The alert chart with the outage and recovery](screenshots/10-19-resolved-detail.png)

*Figure 10.21: The alert's chart: 100, down to 0, back to 100.*

![lb-web Metrics: Health Probe Status split by Backend IP Address](screenshots/10-20-probe-metric-chart.png)

*Figure 10.22: lb-web > Metrics, Health Probe Status split by Backend IP Address: `10.100.1.4` drops to 0 and recovers; `10.100.1.5` stays at 100.*

### The timeline

| Event (20 Dec 2026, UTC) | Time | From the change |
|---|---|---|
| lab-web stopped | 22:15:52 | 0 |
| Probe metric for 10.100.1.4 | 66.67 in the 22:16 minute, 0 from 22:17 | |
| Alert fired | 22:18:21 | **2 min 29 s** |
| Fired email | 22:18 | about 2½ min |
| lab-web started | about 22:27:55 | 0 |
| Probe metric back | 70.83 in the 22:28 minute, 100 from 22:29 | |
| Resolved email | 22:33:14 | **about 5 min 20 s** |

## What I found

1. **Prediction 1 was half right.** The 1-minute check is part of the delay but
   not all of it. A metric alert waits for the minute to finish, then for the
   metric to land in the store (about a minute), then for the next evaluation.
   With the fastest settings, that is 2 to 3 minutes. The load balancer had
   already routed around the failure within seconds: **the system heals long
   before a person is told**.
2. **Prediction 2 was right.** Resolving took about twice as long as firing. A
   metric alert resolves only after the condition has been false for **three
   evaluations in a row**: here the 22:29, 22:30 and 22:31 points, then the
   same ingestion delay. Firing needs one bad point; resolving needs three good
   ones, so a flapping service does not send a stream of fire and resolve
   emails.
3. **The action group is not the slow part.** The email arrived in the same
   minute the alert fired. The delay is all on the detection side.
4. **A VM's status cannot see this failure.** It stayed Running throughout. Only
   a check against the service itself (the probe) noticed.

## Not covered yet

Log Analytics workspace, Azure Monitor Agent and a log alert; the noise test;
the Bicep rebuild; cost and teardown. These sections are written as the lab
continues.
