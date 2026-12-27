#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to list Linode resource locks."""

import ansible_collections.linode.cloud.plugins.module_utils.doc_fragments.lock_list as docs
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
)

module = ListModule(
    result_display_name="Locks",
    result_field_name="locks",
    endpoint_template="/locks",
    result_docs_url="https://techdocs.akamai.com/linode-api/reference/get-resource-locks",
    examples=docs.specdoc_examples,
    result_samples=docs.result_locks_samples,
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
- List and filter on Locks.
module: lock_list
notes: []
options:
  count:
    description:
    - The number of Locks to return.
    - If undefined, all results will be returned.
    required: false
    type: int
  filters:
    description:
    - A list of filters to apply to the resulting Locks.
    elements: dict
    required: false
    suboptions:
      name:
        description:
        - The name of the field to filter on.
        - Valid filterable fields can be found [here](https://techdocs.akamai.com/linode-api/reference/get-resource-locks).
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
    - The order to list Locks in.
    required: false
    type: str
  order_by:
    description:
    - The attribute to order Locks by.
    required: false
    type: str
requirements:
- python >= 3
short_description: List and filter on Locks.
"""
EXAMPLES = r"""
- name: List all locks for the current account
  linode.cloud.lock_list: {}
- name: List all locks with a specific lock type
  linode.cloud.lock_list:
    filters:
    - name: lock_type
      values: cannot_delete
- name: List all locks for a specific entity type
  linode.cloud.lock_list:
    filters:
    - name: entity.type
      values: linode
"""
RETURN = r"""
locks:
  description: The returned Locks.
  elements: dict
  returned: always
  sample:
  - - entity:
        id: 290349
        label: linode290349
        type: linode
        url: /v4/linode/instances/290349
      id: 1
      lock_type: cannot_delete_with_subresources
  type: list
"""

if __name__ == "__main__":
    module.run()
