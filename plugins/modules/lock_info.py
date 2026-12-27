#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to retrieve information about a Linode resource lock."""

import ansible_collections.linode.cloud.plugins.module_utils.doc_fragments.lock as docs_parent
import ansible_collections.linode.cloud.plugins.module_utils.doc_fragments.lock_info as docs
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_info import (
    InfoModule,
    InfoModuleAttr,
    InfoModuleResult,
)
from ansible_specdoc.objects import FieldType
from linode_api4 import Lock

module = InfoModule(
    primary_result=InfoModuleResult(
        field_name="lock",
        field_type=FieldType.dict,
        display_name="Lock",
        samples=docs_parent.result_lock_samples,
    ),
    attributes=[
        InfoModuleAttr(
            display_name="ID",
            name="id",
            type=FieldType.integer,
            get=lambda client, params: client.load(
                Lock, params.get("id")
            )._raw_json,
        ),
    ],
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
- Get info about a Linode Lock.
module: lock_info
notes: []
options:
  id:
    description:
    - The ID of the Lock to resolve.
    required: true
    type: int
requirements:
- python >= 3
short_description: Get info about a Linode Lock.
"""
EXAMPLES = r"""
- name: Get info about a lock by ID
  linode.cloud.lock_info:
    id: 3274
"""
RETURN = r"""
lock:
  description: The returned Lock.
  returned: always
  sample:
  - entity:
      id: 6003234
      label: my-linode
      type: linode
      url: /v4/linode/instances/6003234
    id: 1
    lock_type: cannot_delete
  type: dict
"""

if __name__ == "__main__":
    module.run()
