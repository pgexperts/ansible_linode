#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module contains the implementation of the vpc_ipv6_list module."""

import ansible_collections.linode.cloud.plugins.module_utils.doc_fragments.vpc_ipv6_list as docs
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
    ListModuleParam,
)
from ansible_specdoc.objects import FieldType

module = ListModule(
    result_display_name="VPC IPv6 Addresses",
    result_field_name="addresses",
    endpoint_template="/vpcs/{vpc_id}/ipv6s",
    result_docs_url="https://techdocs.akamai.com/linode-api/reference/get-vpc-ipv6s",
    examples=docs.specdoc_examples,
    result_samples=docs.result_addresses_samples,
    params=[
        ListModuleParam(
            display_name="VPC",
            name="vpc_id",
            type=FieldType.integer,
        )
    ],
    description=[
        "List and filter on all VPC IPv6 addresses for a given VPC.",
        "NOTE: IPv6 VPCs may not currently be available to all users.",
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
- List and filter on all VPC IPv6 addresses for a given VPC.
- 'NOTE: IPv6 VPCs may not currently be available to all users.'
module: vpc_ipv6_list
notes: []
options:
  count:
    description:
    - The number of VPC IPv6 Addresses to return.
    - If undefined, all results will be returned.
    required: false
    type: int
  filters:
    description:
    - A list of filters to apply to the resulting VPC IPv6 Addresses.
    elements: dict
    required: false
    suboptions:
      name:
        description:
        - The name of the field to filter on.
        - Valid filterable fields can be found [here](https://techdocs.akamai.com/linode-api/reference/get-vpc-ipv6s).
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
    - The order to list VPC IPv6 Addresses in.
    required: false
    type: str
  order_by:
    description:
    - The attribute to order VPC IPv6 Addresses by.
    required: false
    type: str
  vpc_id:
    description:
    - The parent VPC for the VPC IPv6 Addresses.
    required: true
    type: int
requirements:
- python >= 3
short_description: 'List and filter on all VPC IPv6 addresses for a given VPC. NOTE:
  IPv6 VPCs may not currently be available to all users.'
"""
EXAMPLES = r"""
- name: List all IPv6 addresses for a specific VPC.
  linode.cloud.vpc_ipv6_list:
    vpc_id: 12345
"""
RETURN = r"""
addresses:
  description: The returned VPC IPv6 Addresses.
  elements: dict
  returned: always
  sample:
  - - active: false
      address: null
      address_range: null
      config_id: 123
      database_id: null
      gateway: null
      interface_id: 123
      ipv6_addresses:
      - slaac_address: 2001:db8:acad:1:abcd:ef12:3456:7890
      ipv6_is_public: false
      ipv6_range: 2001:db8:acad:1::/64
      linode_id: 123
      nat_1_1: ''
      nodebalancer_id: null
      prefix: 64
      region: us-mia
      subnet_id: 123
      subnet_mask: ''
      vpc_id: 123
    - active: false
      address: null
      address_range: null
      config_id: 123
      database_id: null
      gateway: null
      interface_id: 123
      ipv6_addresses: []
      ipv6_is_public: false
      ipv6_range: 2001:db8::/64
      linode_id: 123
      nat_1_1: ''
      nodebalancer_id: null
      prefix: 64
      region: us-mia
      subnet_id: 271170
      subnet_mask: ''
      vpc_id: 262108
    - active: false
      address: null
      address_range: null
      config_id: 123
      database_id: null
      gateway: null
      interface_id: 123
      ipv6_addresses: []
      ipv6_is_public: false
      ipv6_range: 2001:db8::/64
      linode_id: 123
      nat_1_1: ''
      nodebalancer_id: null
      prefix: 64
      region: us-mia
      subnet_id: 123
      subnet_mask: ''
      vpc_id: 123
  type: list
"""

if __name__ == "__main__":
    module.run()
