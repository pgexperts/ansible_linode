#!/usr/bin/python
# -*- coding: utf-8 -*-

"""Implementation for the linode.cloud.instance_interface_firewall_list module."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    instance_interface_firewall_list as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
    ListModuleParam,
)
from ansible_specdoc.objects import FieldType

module = ListModule(
    result_display_name="Linode Interface Firewalls",
    result_field_name="firewalls",
    endpoint_template="/linode/instances/{linode_id}/interfaces/{interface_id}/firewalls",
    result_docs_url="https://techdocs.akamai.com/linode-api/reference/"
    + "get-linode-interface-firewalls",
    result_samples=docs.result_firewalls_samples,
    examples=docs.specdoc_examples,
    params=[
        ListModuleParam(
            display_name="Instance", name="linode_id", type=FieldType.integer
        ),
        ListModuleParam(
            display_name="Linode Interface",
            name="interface_id",
            type=FieldType.integer,
        ),
    ],
)


SPECDOC_META = module.spec

DOCUMENTATION = r"""
author:
- Luke Murphy (@decentral1se)
- Charles Kenney (@charliekenney23)
- Phillip Campbell (@phillc)
- Lena Garber (@lbgarber)
- Jacob Riddle (@jriddle)
- Zhiwei Liang (@zliang)
- Ye Chen (@yechen)
- Youjung Kim (@ykim)
- Vinay Shanthegowda (@vshanthe)
- Erik Zilber (@ezilber)
description:
- List and filter on Linode Interface Firewalls.
module: instance_interface_firewall_list
notes: []
options:
  count:
    description:
    - The number of Linode Interface Firewalls to return.
    - If undefined, all results will be returned.
    required: false
    type: int
  filters:
    description:
    - A list of filters to apply to the resulting Linode Interface Firewalls.
    elements: dict
    required: false
    suboptions:
      name:
        description:
        - The name of the field to filter on.
        - Valid filterable fields can be found [here](https://techdocs.akamai.com/linode-api/reference/get-linode-interface-firewalls).
        required: true
        type: str
      values:
        description:
        - A list of values to allow for this field.
        - Fields will pass this filter if at least one of these values matches.
        elements: str
        required: true
        type: list
    type: list
  interface_id:
    description:
    - The parent Linode Interface for the Linode Interface Firewalls.
    required: true
    type: int
  linode_id:
    description:
    - The parent Instance for the Linode Interface Firewalls.
    required: true
    type: int
  order:
    choices:
    - desc
    - asc
    default: asc
    description:
    - The order to list Linode Interface Firewalls in.
    required: false
    type: str
  order_by:
    description:
    - The attribute to order Linode Interface Firewalls by.
    required: false
    type: str
requirements:
- python >= 3
short_description: List and filter on Linode Interface Firewalls.
"""
EXAMPLES = r"""
- name: List all firewalls under a Linode Interface
  linode.cloud.instance_interface_firewall_list:
    linode_id: 12345
    interface_id: 789
- name: List all firewalls matching the label my-firewall under a Linode Interface
  linode.cloud.instance_interface_firewall_list:
    linode_id: 12345
    interface_id: 789
    filters:
    - name: label
      values: my-firewall
"""
RETURN = r"""
firewalls:
  description: The returned Linode Interface Firewalls.
  elements: dict
  returned: always
  sample:
  - - created: '2025-01-01T00:01:01'
      id: 123
      label: firewall123
      rules:
        inbound:
        - action: ACCEPT
          addresses:
            ipv4:
            - 192.0.2.0/24
            - 192.0.2.148/24
            ipv6:
            - 2001:DB8::/128
          description: An example firewall rule description.
          label: firewallrule123
          ports: 22-24, 80, 443
          protocol: TCP
        inbound_policy: DROP
        outbound:
        - action: ACCEPT
          addresses:
            ipv4:
            - 192.0.2.0/24
            - 192.0.2.156/24
            ipv6:
            - 2001:DB8::/128
          description: An example firewall rule description.
          label: firewallrule123
          ports: 22-24, 80, 443
          protocol: TCP
        outbound_policy: DROP
      status: enabled
      tags:
      - example tag
      - another example
      updated: '2025-01-02T00:01:01'
  type: list
"""

if __name__ == "__main__":
    module.run()
