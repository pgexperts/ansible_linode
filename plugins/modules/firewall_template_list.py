#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to list all Linode firewall templates."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    firewall_template_list as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
)

module = ListModule(
    result_display_name="Firewall Templates",
    result_field_name="firewall_templates",
    endpoint_template="/networking/firewalls/templates",
    result_docs_url="https://techdocs.akamai.com/linode-api/reference/get-firewall-templates",
    examples=docs.specdoc_examples,
    result_samples=docs.result_firewall_templates_samples,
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
- List and filter on Firewall Templates.
module: firewall_template_list
notes: []
options:
  count:
    description:
    - The number of Firewall Templates to return.
    - If undefined, all results will be returned.
    required: false
    type: int
  filters:
    description:
    - A list of filters to apply to the resulting Firewall Templates.
    elements: dict
    required: false
    suboptions:
      name:
        description:
        - The name of the field to filter on.
        - Valid filterable fields can be found [here](https://techdocs.akamai.com/linode-api/reference/get-firewall-templates).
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
  order:
    choices:
    - desc
    - asc
    default: asc
    description:
    - The order to list Firewall Templates in.
    required: false
    type: str
  order_by:
    description:
    - The attribute to order Firewall Templates by.
    required: false
    type: str
requirements:
- python >= 3
short_description: List and filter on Firewall Templates.
"""
EXAMPLES = r"""
- name: List all of the firewall templates
  linode.cloud.firewall_template_list: {}
"""
RETURN = r"""
firewall_templates:
  description: The returned Firewall Templates.
  elements: dict
  returned: always
  sample:
  - - rules:
        inbound:
        - action: ACCEPT
          addresses:
            ipv4:
            - 0.0.0.0/0
            ipv6:
            - ::/0
          description: Accept inbound SSH
          label: accept-inbound-ssh
          ports: '22'
          protocol: TCP
        - action: ACCEPT
          addresses:
            ipv4:
            - 0.0.0.0/0
            ipv6:
            - ::/0
          description: Accept inbound ICMP
          label: accept-inbound-icmp
          protocol: ICMP
        - action: ACCEPT
          addresses:
            ipv4:
            - 10.0.0.0/8
            - 192.168.0.0/17
            - 172.16.0.0/12
          description: Accept inbound RFC-1918
          label: accept-inbound-rfc1918
          ports: 1-65535
          protocol: TCP
        - action: ACCEPT
          addresses:
            ipv4:
            - 10.0.0.0/8
            - 192.168.0.0/17
            - 172.16.0.0/12
          description: Accept inbound RFC-1918
          label: accept-inbound-rfc1918
          ports: 1-65535
          protocol: UDP
        inbound_policy: DROP
        outbound: []
        outbound_policy: ACCEPT
      slug: vpc
    - rules:
        inbound:
        - action: ACCEPT
          addresses:
            ipv4:
            - 0.0.0.0/0
            ipv6:
            - ::/0
          description: Accept inbound SSH
          label: accept-inbound-ssh
          ports: '22'
          protocol: TCP
        - action: ACCEPT
          addresses:
            ipv4:
            - 0.0.0.0/0
            ipv6:
            - ::/0
          description: Accept inbound ICMP
          label: accept-inbound-icmp
          protocol: ICMP
        inbound_policy: DROP
        outbound: []
        outbound_policy: ACCEPT
      slug: public
  type: list
"""

if __name__ == "__main__":
    module.run()
