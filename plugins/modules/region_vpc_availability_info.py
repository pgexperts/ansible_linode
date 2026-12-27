#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to retrieve VPC availability information for a Linode Region."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    region_vpc_availability_info as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_info import (
    InfoModule,
    InfoModuleAttr,
    InfoModuleResult,
)
from ansible_specdoc.objects import FieldType
from linode_api4 import Region

module = InfoModule(
    examples=docs.specdoc_examples,
    primary_result=InfoModuleResult(
        display_name="Region VPC Availability",
        field_name="vpc_availability",
        field_type=FieldType.dict,
        docs_url="TODO",
        samples=docs.result_vpc_availability_samples,
    ),
    attributes=[
        InfoModuleAttr(
            name="region",
            display_name="Region",
            type=FieldType.string,
            get=lambda client, params: client.load(
                Region, params.get("region")
            ).vpc_availability._serialize(),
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
- Get info about a Linode Region VPC Availability.
module: region_vpc_availability_info
notes: []
options:
  region:
    description:
    - The Region of the Region VPC Availability to resolve.
    required: true
    type: str
requirements:
- python >= 3
short_description: Get info about a Linode Region VPC Availability.
"""
EXAMPLES = r"""
- name: Get info about VPC availability for a region
  linode.cloud.region_vpc_availability_info:
    region: us-east
"""
RETURN = r"""
vpc_availability:
  description: The returned Region VPC Availability.
  returned: always
  sample:
  - available: true
    available_ipv6_prefix_lengths:
    - 52
    region: us-east
  type: dict
"""

if __name__ == "__main__":
    module.run()
