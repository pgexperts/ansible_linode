#!/usr/bin/python
# -*- coding: utf-8 -*-

"""Implementation for linode.cloud.vpc_default_ranges_info module."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    vpc_default_ranges as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_info import (
    InfoModule,
    InfoModuleResult,
)
from ansible_specdoc.objects import FieldType

module = InfoModule(
    examples=docs.specdoc_examples,
    primary_result=InfoModuleResult(
        display_name="VPC Default Ranges",
        field_name="vpc_default_ranges",
        field_type=FieldType.dict,
        docs_url="https://techdocs.akamai.com/linode-api/reference/get-vpcs-default-ranges",
        samples=docs.result_samples,
        get=lambda client, params: client.vpcs.default_ranges()._serialize(),
    ),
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
- Get info about a Linode VPC Default Ranges.
module: vpc_default_ranges_info
notes: []
options: {}
requirements:
- python >= 3
short_description: Get info about a Linode VPC Default Ranges.
"""
EXAMPLES = r"""
- name: Get info about the default and forbidden IPv4 address ranges for VPCs
  linode.cloud.vpc_default_ranges_info: null
"""
RETURN = r"""
vpc_default_ranges:
  description: The returned VPC Default Ranges.
  returned: always
  sample:
  - default_ipv4_ranges:
    - 10.0.0.0/8
    - 172.16.0.0/12
    - 192.168.0.0/17
    forbidden_ipv4_ranges:
    - 0.0.0.0/8
    - 10.64.12.199/24
    - 172.21.89.19/15
    - 192.168.128.0/17
    - 203.0.113.190/32
  type: dict
"""

if __name__ == "__main__":
    module.run()
