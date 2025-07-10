import os
import jinja2
import yaml
from yaml import load, dump
try:
    from yaml import CLoader as Loader, CDumper as Dumper
except ImportError:
    from yaml import Loader, Dumper
import ipaddress

IP_UNDERLAY_RANGE = "10.100.0.0/16"
AS_UNDERLAY_START = 200
LEAF_OVERLAY_RANGE = "10.101.0.0/16"
SPINE_OVERLAY_RANGE = "10.102.0.0/16"
AS_OVERLAY = 100
CIDR_UNDERLAY = 31

IP_UNDERLAY_PARSED = ipaddress.ip_network(IP_UNDERLAY_RANGE)
IP_UNDERLAY_LIST = list(IP_UNDERLAY_PARSED.subnets(new_prefix=CIDR_UNDERLAY))
LEAF_OVERLAY_PARSED = ipaddress.ip_network(LEAF_OVERLAY_RANGE)
LEAF_OVERLAY_LIST = list(LEAF_OVERLAY_PARSED.hosts())
SPINE_OVERLAY_PARSED = ipaddress.ip_network(SPINE_OVERLAY_RANGE)
SPINE_OVERLAY_LIST = list(SPINE_OVERLAY_PARSED.hosts())

config = None
with open("big_clos.clab.yaml", "r") as f:
    clab_yaml = f.read()
    config = yaml.load(clab_yaml, Loader=Loader)

node_list = config['topology']['nodes'].keys()
# print("Node List: ", node_list)

max_leaf = 0
max_spine = 0
for node in node_list:
    if not node.startswith('node'):
        continue
    l = node.split('node')
    l = l[1].split('-')
    if l[0] == '1':
        max_leaf = max(max_leaf, int(l[1]))
    elif l[0] == '2':
        max_spine = max(max_spine, int(l[1]))

interfaces = {}
bgp = {}
for spine in range(1, max_spine + 1):
    interfaces[f"node2-{spine}"] = {}
    bgp[f"node2-{spine}"] = {}

for leaf in range(1, max_leaf + 1):
    interfaces[f"node1-{leaf}"] = {}
    bgp[f"node1-{leaf}"] = {}
    for spine in range(1, max_spine + 1):
        ip = IP_UNDERLAY_LIST.pop(0)
        hosts = list(ip.hosts())
        interfaces[f"node1-{leaf}"][f"ethernet-1/{spine}"] = str(hosts[1])
        interfaces[f"node2-{spine}"][f"ethernet-1/{leaf}"] = str(hosts[0])
        bgp[f"node2-{spine}"][str(hosts[1])] = AS_UNDERLAY_START + leaf
        bgp[f"node1-{leaf}"][str(hosts[0])] = AS_UNDERLAY_START

# print(bgp)
# print(interfaces)

"""
Leaf format: node1-<number>
Spine format: node2-<number>
"""
spine_addresses = [str(SPINE_OVERLAY_LIST[spine - 1]) for spine in range(1, max_spine + 1)]
for spine in range(1, max_spine + 1):
    template_file = f"templates/spine.j2"
    template_loader = jinja2.FileSystemLoader(searchpath=os.path.dirname(template_file))
    template_env = jinja2.Environment(loader=template_loader)
    template = template_env.get_template(os.path.basename(template_file))
    config = template.render(
        interfaces=interfaces[f"node2-{spine}"],
        mtu=9000,
        mask=CIDR_UNDERLAY,
        system_mask=32,
        overlay_ip = str(SPINE_OVERLAY_LIST[spine - 1]),
        asn=AS_UNDERLAY_START,
        overlay_asn=AS_OVERLAY,
        system_int={"system0": str(SPINE_OVERLAY_LIST[spine - 1])},
        cluster_id=f"10.10.10.{spine}",
        bgp=bgp[f"node2-{spine}"],
    )
    # print(config)
    # break
    with open(f"configs/node2-{spine}.cfg", "w") as f:
        print(f"Generating config for spine{spine}")
        f.write(config)

for leaf in range(1, max_leaf + 1):
    template_file = f"templates/leaf.j2"
    template_loader = jinja2.FileSystemLoader(searchpath=os.path.dirname(template_file))
    template_env = jinja2.Environment(loader=template_loader)
    template = template_env.get_template(os.path.basename(template_file))
    config = template.render(
        interfaces=interfaces[f"node1-{leaf}"],
        mtu=9000,
        mask=CIDR_UNDERLAY,
        system_mask=32,
        overlay_ip = str(LEAF_OVERLAY_LIST[leaf - 1]),
        asn=AS_UNDERLAY_START+leaf,
        overlay_asn=AS_OVERLAY,
        system_int={"system0": str(LEAF_OVERLAY_LIST[leaf - 1])},
        bgp=bgp[f"node1-{leaf}"],
        bgp_overlay=spine_addresses,
    )
    # print(config)
    # break
    with open(f"configs/node1-{leaf}.cfg", "w") as f:
        print(f"Generating config for leaf{leaf}")
        f.write(config)

clients = []
for leaf in range(1, max_leaf + 1):
    client = {
        "name": f"client{leaf}",
        "ip": f"10.2.128.{leaf}/24",
        "mac": f"02:00:00:01:01:{leaf:02d}",
        "link": f'"node1-{leaf}:e1-10", "client{leaf}:eth1"',
    }
    clients.append(client)

template_file = f"templates/topology.j2"
template_loader = jinja2.FileSystemLoader(searchpath=os.path.dirname(template_file))
template_env = jinja2.Environment(loader=template_loader)
template = template_env.get_template(os.path.basename(template_file))
config = template.render(
    clients = clients,
)
print(config)
