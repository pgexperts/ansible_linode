#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to retrieve information about a Linode NAT Gateway."""

import ansible_collections.linode.cloud.plugins.module_utils.doc_fragments.natgateway as docs_parent
import ansible_collections.linode.cloud.plugins.module_utils.doc_fragments.natgateway_info as docs
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_info import (
    InfoModule,
    InfoModuleAttr,
    InfoModuleResult,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_helper import (
    safe_find,
)
from ansible_specdoc.objects import FieldType
from linode_api4 import NATGateway

module = InfoModule(
    examples=docs.specdoc_examples,
    primary_result=InfoModuleResult(
        display_name="NAT Gateway",
        field_name="natgateway",
        field_type=FieldType.dict,
        docs_url="https://techdocs.akamai.com/linode-api/reference/get-natgateway",
        samples=docs_parent.result_natgateway_samples,
    ),
    attributes=[
        InfoModuleAttr(
            name="id",
            display_name="ID",
            type=FieldType.string,
            get=lambda client, params: client.load(
                NATGateway, params.get("id")
            )._raw_json,
        ),
        InfoModuleAttr(
            name="label",
            display_name="label",
            type=FieldType.string,
            get=lambda client, params: safe_find(
                client.networking.natgateways,
                NATGateway.label == params.get("label"),
                raise_not_found=True,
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
- Get info about a Linode NAT Gateway.
module: natgateway_info
notes: []
options:
  id:
    description:
    - The ID of the NAT Gateway to resolve.
    required: false
    type: str
  label:
    description:
    - The label of the NAT Gateway to resolve.
    required: false
    type: str
requirements:
- python >= 3
short_description: Get info about a Linode NAT Gateway.
"""
EXAMPLES = r"""
- name: Get info about a NAT Gateway by label
  linode.cloud.natgateway_info:
    label: my-nat-gateway
- name: Get info about a NAT Gateway by ID
  linode.cloud.natgateway_info:
    id: 123
"""
RETURN = r"""
natgateway:
  description: The returned NAT Gateway.
  returned: always
  sample:
  - address_autoscale_max: 0
    addresses:
    - address: 203.0.113.42
    - address: 203.0.113.43
    created: '2026-01-01T00:01:01'
    default_ports_per_interface: 4096
    id: 123
    label: my-ng
    portset_assignments: 0
    portset_capacity: 30
    region: us-east
    updated: '2026-03-01T00:01:01'
    vpc_subnet:
      id: 42
      label: my-subnet
      type: vpc_subnet
      url: https://www.something.com/vpcs/42/subnets/41
      vpc_id: 13
      vpc_label: my-vpc
  type: dict
"""

if __name__ == "__main__":
    module.run()
