#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to list a Linode NAT Gateway's Interfaces that are actively using
the specified NAT Gateway IP Address."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    natgateway_address_interface_list as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
    ListModuleParam,
)
from ansible_specdoc.objects import FieldType

module = ListModule(
    result_display_name="NAT Gateway Interfaces",
    result_field_name="interfaces",
    endpoint_template="/networking/natgateways/{id}/addresses/{address}/interfaces",
    result_docs_url=(
        "https://techdocs.akamai.com/linode-api/reference/"
        "get-natgateway-address-interfaces"
    ),
    result_samples=docs.result_natgateway_address_interface_samples,
    examples=docs.specdoc_examples,
    params=[
        ListModuleParam(
            display_name="NAT Gateway",
            name="id",
            type=FieldType.integer,
        ),
        ListModuleParam(
            display_name="NAT Gateway Address",
            name="address",
            type=FieldType.string,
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
- List and filter on NAT Gateway Interfaces.
module: natgateway_address_interface_list
notes: []
options:
  address:
    description:
    - The parent NAT Gateway Address for the NAT Gateway Interfaces.
    required: true
    type: str
  count:
    description:
    - The number of NAT Gateway Interfaces to return.
    - If undefined, all results will be returned.
    required: false
    type: int
  filters:
    description:
    - A list of filters to apply to the resulting NAT Gateway Interfaces.
    elements: dict
    required: false
    suboptions:
      name:
        description:
        - The name of the field to filter on.
        - Valid filterable fields can be found [here](https://techdocs.akamai.com/linode-api/reference/get-natgateway-address-interfaces).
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
  id:
    description:
    - The parent NAT Gateway for the NAT Gateway Interfaces.
    required: true
    type: int
  order:
    choices:
    - desc
    - asc
    default: asc
    description:
    - The order to list NAT Gateway Interfaces in.
    required: false
    type: str
  order_by:
    description:
    - The attribute to order NAT Gateway Interfaces by.
    required: false
    type: str
requirements:
- python >= 3
short_description: List and filter on NAT Gateway Interfaces.
"""
EXAMPLES = r"""
- name: List the Interfaces for a NAT Gateway that are using the specified IP Address
  linode.cloud.natgateway_address_interface_list:
    id: 123
    address: 203.0.113.43
"""
RETURN = r"""
interfaces:
  description: The returned NAT Gateway Interfaces.
  elements: dict
  returned: always
  sample:
  - - id: 142
      linode:
        id: 1001
        label: linode1001
        type: linode
        url: /v4/linode/instances/1001
    - id: 143
      linode:
        id: 1002
        label: linode1002
        type: linode
        url: /v4/linode/instances/1002
  type: list
"""

if __name__ == "__main__":
    module.run()
