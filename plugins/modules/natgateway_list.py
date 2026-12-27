#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to list Linode NAT Gateways."""

import ansible_collections.linode.cloud.plugins.module_utils.doc_fragments.natgateway_list as docs
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
)

module = ListModule(
    result_display_name="NAT Gateways",
    result_field_name="natgateways",
    endpoint_template="/networking/natgateways",
    result_docs_url="https://techdocs.akamai.com/linode-api/reference/get-natgateways",
    result_samples=docs.result_natgateways_samples,
    examples=docs.specdoc_examples,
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
- List and filter on NAT Gateways.
module: natgateway_list
notes: []
options:
  count:
    description:
    - The number of NAT Gateways to return.
    - If undefined, all results will be returned.
    required: false
    type: int
  filters:
    description:
    - A list of filters to apply to the resulting NAT Gateways.
    elements: dict
    required: false
    suboptions:
      name:
        description:
        - The name of the field to filter on.
        - Valid filterable fields can be found [here](https://techdocs.akamai.com/linode-api/reference/get-natgateways).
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
    - The order to list NAT Gateways in.
    required: false
    type: str
  order_by:
    description:
    - The attribute to order NAT Gateways by.
    required: false
    type: str
requirements:
- python >= 3
short_description: List and filter on NAT Gateways.
"""
EXAMPLES = r"""
- name: List all of the NAT Gateways for the current Linode Account
  linode.cloud.natgateway_list: {}
- name: List the latest 5 NAT Gateways for the current Linode Account
  linode.cloud.natgateway_list:
    count: 5
    order_by: created
    order: desc
"""
RETURN = r"""
natgateways:
  description: The returned NAT Gateways.
  elements: dict
  returned: always
  sample:
  - - address_autoscale_max: 0
      addresses:
      - address: 203.0.113.42
      - address: 203.0.113.43
      created: '2026-01-01T00:01:01'
      default_ports_per_interface: 4096
      id: 42
      label: reserved-ips-natgateway
      portset_assignments: 0
      portset_capacity: 65536
      region: gb-lon
      updated: '2026-03-01T00:01:01'
      vpc_subnet:
        id: 42
        label: my-subnet
        vpc_id: 13
        vpc_label: my-vpc
    - address_autoscale_max: 4
      addresses:
      - address: 203.0.113.44
      created: '2026-01-02T00:01:01'
      default_ports_per_interface: 4096
      id: 43
      label: autoscale-natgateway
      portset_assignments: 12
      portset_capacity: 32768
      region: gb-lon
      updated: '2026-03-01T00:01:01'
      vpc_subnet: null
  type: list
"""

if __name__ == "__main__":
    module.run()
