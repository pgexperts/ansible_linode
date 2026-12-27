#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module contains the functionality for the Image Share Group info module."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    image_share_group_info as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_info import (
    InfoModule,
    InfoModuleAttr,
    InfoModuleResult,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_helper import (
    safe_find,
)
from ansible_specdoc.objects import FieldType
from linode_api4 import ImageShareGroup

module = InfoModule(
    primary_result=InfoModuleResult(
        field_name="image_share_group",
        field_type=FieldType.dict,
        display_name="Image Share Group",
        docs_url="https://techdocs.akamai.com/linode-api/reference/get-sharegroup",
        samples=docs.result_image_share_group_samples,
    ),
    attributes=[
        InfoModuleAttr(
            display_name="ID",
            name="id",
            type=FieldType.integer,
            get=lambda client, params: client.load(
                ImageShareGroup,
                params.get("id"),
            )._raw_json,
        ),
        InfoModuleAttr(
            display_name="label",
            name="label",
            type=FieldType.string,
            get=lambda client, params: safe_find(
                client.sharegroups,
                ImageShareGroup.label == params.get("label"),
                raise_not_found=True,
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
- Get info about a Linode Image Share Group.
module: image_share_group_info
notes: []
options:
  id:
    description:
    - The ID of the Image Share Group to resolve.
    required: false
    type: int
  label:
    description:
    - The label of the Image Share Group to resolve.
    required: false
    type: str
requirements:
- python >= 3
short_description: Get info about a Linode Image Share Group.
"""
EXAMPLES = r"""
- name: Get info about an Image Share Group by label
  linode.cloud.image_share_group_info:
    label: example-image-share-group
"""
RETURN = r"""
image_share_group:
  description: The returned Image Share Group.
  returned: always
  sample:
  - created: '2025-04-14T22:44:02'
    description: Example.
    expiry: '2025-04-14T22:44:02'
    id: 1
    images_count: 0
    is_suspended: false
    label: example-image-share-group
    members_count: 0
    updated: '2025-04-14T22:44:02'
    uuid: 1533863e-16a4-47b5-b829-ac0f35c13278
  type: dict
"""

if __name__ == "__main__":
    module.run()
