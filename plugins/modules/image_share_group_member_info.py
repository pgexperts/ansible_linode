#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module contains the functionality for the Image Share Group Member info module."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    image_share_group_member_info as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_info import (
    InfoModule,
    InfoModuleAttr,
    InfoModuleParam,
    InfoModuleResult,
)
from ansible_specdoc.objects import FieldType
from linode_api4 import ImageShareGroup

module = InfoModule(
    primary_result=InfoModuleResult(
        field_name="image_share_group_member",
        field_type=FieldType.dict,
        display_name="Image Share Group Member",
        docs_url="https://techdocs.akamai.com/linode-api/reference/get-sharegroup-member-token",
        samples=docs.result_image_share_group_member_samples,
    ),
    params=[
        InfoModuleParam(
            display_name="Image Share Group",
            name="sharegroup_id",
            type=FieldType.integer,
        )
    ],
    attributes=[
        InfoModuleAttr(
            display_name="Token UUID",
            name="token_uuid",
            type=FieldType.string,
            get=lambda client, params: next(
                (
                    m.__dict__
                    for m in client.load(
                        ImageShareGroup,
                        params.get("sharegroup_id"),
                    ).get_members()
                    if m.token_uuid == params.get("token_uuid")
                ),
                None,
            ),
        ),
        InfoModuleAttr(
            display_name="label",
            name="label",
            type=FieldType.string,
            get=lambda client, params: next(
                (
                    m.__dict__
                    for m in client.load(
                        ImageShareGroup,
                        params.get("sharegroup_id"),
                    ).get_members()
                    if m.label == params.get("label")
                ),
                None,
            ),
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
- Get info about a Linode Image Share Group Member.
module: image_share_group_member_info
notes: []
options:
  label:
    description:
    - The label of the Image Share Group Member to resolve.
    required: false
    type: str
  sharegroup_id:
    description:
    - The ID of the Image Share Group for this resource.
    required: true
    type: int
  token_uuid:
    description:
    - The Token UUID of the Image Share Group Member to resolve.
    required: false
    type: str
requirements:
- python >= 3
short_description: Get info about a Linode Image Share Group Member.
"""
EXAMPLES = r"""
- name: Get info about an Image Share Group Member by label
  linode.cloud.image_share_group_member_info:
    sharegroup_id: 123456
    label: example-image-share-group-member
"""
RETURN = r"""
image_share_group_member:
  description: The returned Image Share Group Member.
  returned: always
  sample:
  - created: '2025-08-04T10:07:59'
    expiry: '2025-08-04T10:08:01'
    label: Engineering - Backend
    status: active
    token_uuid: 4591075e-4ba8-43c9-a521-928c3d4a135d
    updated: '2025-08-04T10:08:00'
  type: dict
"""

if __name__ == "__main__":
    module.run()
