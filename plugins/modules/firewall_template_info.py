#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to retrieve information about a Linode firewall template."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    firewall_template_info as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_info import (
    InfoModule,
    InfoModuleAttr,
    InfoModuleResult,
)
from ansible_specdoc.objects import (
    FieldType,
)
from linode_api4 import FirewallTemplate

module = InfoModule(
    examples=docs.specdoc_examples,
    primary_result=InfoModuleResult(
        display_name="Firewall Template",
        field_name="firewall_template",
        field_type=FieldType.dict,
        docs_url="https://techdocs.akamai.com/linode-api/reference/get-firewall-template",
        samples=docs.result_firewall_template_samples,
        get=lambda client, _: client.load(FirewallTemplate, None)._raw_json,
    ),
    attributes=[
        InfoModuleAttr(
            display_name="Slug",
            name="slug",
            type=FieldType.string,
            get=lambda client, params: client.load(
                FirewallTemplate,
                params.get("slug"),
            )._raw_json,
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
- Get info about a Linode Firewall Template.
module: firewall_template_info
notes: []
options:
  slug:
    description:
    - The Slug of the Firewall Template to resolve.
    required: true
    type: str
requirements:
- python >= 3
short_description: Get info about a Linode Firewall Template.
"""
EXAMPLES = r"""
- name: Get info about a Firewall Template by slug
  linode.cloud.firewall_template_info:
    slug: public
"""
RETURN = r"""
firewall_template:
  description: The returned Firewall Template.
  returned: always
  sample:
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
  type: dict
"""

if __name__ == "__main__":
    module.run()
