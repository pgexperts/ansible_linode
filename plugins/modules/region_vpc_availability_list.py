#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module contains the implementation of the region_vpc_availability_list module."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    region_vpc_availability_list as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
)

module = ListModule(
    result_display_name="Region VPC Availability",
    result_field_name="vpc_availabilities",
    endpoint_template="/regions/vpc-availability",
    result_docs_url="TBD",
    examples=docs.specdoc_examples,
    result_samples=docs.result_vpc_availabilities_samples,
    description=[
        "List and filter on VPC availability for all regions.",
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
- List and filter on VPC availability for all regions.
module: region_vpc_availability_list
notes: []
options:
  count:
    description:
    - The number of Region VPC Availability to return.
    - If undefined, all results will be returned.
    required: false
    type: int
  filters:
    description:
    - A list of filters to apply to the resulting Region VPC Availability.
    elements: dict
    required: false
    suboptions:
      name:
        description:
        - The name of the field to filter on.
        - Valid filterable fields can be found [here](TBD).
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
    - The order to list Region VPC Availability in.
    required: false
    type: str
  order_by:
    description:
    - The attribute to order Region VPC Availability by.
    required: false
    type: str
requirements:
- python >= 3
short_description: List and filter on VPC availability for all regions.
"""
EXAMPLES = r"""
- name: List VPC availability for all regions.
  linode.cloud.region_vpc_availability_list: {}
"""
RETURN = r"""
vpc_availabilities:
  description: The returned Region VPC Availability.
  elements: dict
  returned: always
  sample:
  - - available: true
      available_ipv6_prefix_lengths:
      - 52
      region: au-mel
    - available: false
      available_ipv6_prefix_lengths: []
      region: nz-akl-1
  type: list
"""

if __name__ == "__main__":
    module.run()
