#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to list NAT Gateway Types."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    natgateway_type_list as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
)

module = ListModule(
    result_display_name="NAT Gateway Types",
    result_field_name="natgateway_types",
    endpoint_template="/networking/natgateways/types",
    result_docs_url="https://techdocs.akamai.com/linode-api/reference/get-natgateway-types",
    examples=docs.specdoc_examples,
    result_samples=docs.result_natgateway_type_samples,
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
- List and filter on NAT Gateway Types.
module: natgateway_type_list
notes: []
options:
  count:
    description:
    - The number of NAT Gateway Types to return.
    - If undefined, all results will be returned.
    required: false
    type: int
  filters:
    description:
    - A list of filters to apply to the resulting NAT Gateway Types.
    elements: dict
    required: false
    suboptions:
      name:
        description:
        - The name of the field to filter on.
        - Valid filterable fields can be found [here](https://techdocs.akamai.com/linode-api/reference/get-natgateway-types).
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
    - The order to list NAT Gateway Types in.
    required: false
    type: str
  order_by:
    description:
    - The attribute to order NAT Gateway Types by.
    required: false
    type: str
requirements:
- python >= 3
short_description: List and filter on NAT Gateway Types.
"""
EXAMPLES = r"""
- name: List all of the NAT Gatewat Types
  linode.cloud.natgateway_type_list: {}
"""
RETURN = r"""
natgateway_types:
  description: The returned NAT Gateway Types.
  elements: dict
  returned: always
  sample:
  - - id: g1-natgateway
      label: NAT Gateway
      price:
        hourly: 0.035
      region_prices: []
      transfer: 0
  type: list
"""

if __name__ == "__main__":
    module.run()
