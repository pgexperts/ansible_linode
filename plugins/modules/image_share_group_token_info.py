#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module contains the functionality for the Image Share Group Token info module."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    image_share_group_token_info as docs,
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
from linode_api4 import ImageShareGroupToken

module = InfoModule(
    primary_result=InfoModuleResult(
        field_name="image_share_group_token",
        field_type=FieldType.dict,
        display_name="Image Share Group Token",
        docs_url="https://techdocs.akamai.com/linode-api/reference/get-sharegroup-token",
        samples=docs.result_image_share_group_token_samples,
    ),
    attributes=[
        InfoModuleAttr(
            display_name="Token UUID",
            name="token_uuid",
            type=FieldType.string,
            get=lambda client, params: client.load(
                ImageShareGroupToken,
                params.get("token_uuid"),
            )._raw_json,
        ),
        InfoModuleAttr(
            display_name="label",
            name="label",
            type=FieldType.string,
            get=lambda client, params: safe_find(
                client.sharegroups.tokens,
                ImageShareGroupToken.label == params.get("label"),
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
- Get info about a Linode Image Share Group Token.
module: image_share_group_token_info
notes: []
options:
  label:
    description:
    - The label of the Image Share Group Token to resolve.
    required: false
    type: str
  token_uuid:
    description:
    - The Token UUID of the Image Share Group Token to resolve.
    required: false
    type: str
requirements:
- python >= 3
short_description: Get info about a Linode Image Share Group Token.
"""
EXAMPLES = r"""
- name: Get info about an Image Share Group Token by label
  linode.cloud.image_share_group_token_info:
    label: example-image-share-group-token
"""
RETURN = r"""
image_share_group_token:
  description: The returned Image Share Group Token.
  returned: always
  sample:
  - created: '2025-08-04T10:09:09'
    expiry: '2025-08-04T10:09:11'
    label: example-token
    sharegroup_label: example-sharegroup
    sharegroup_uuid: e1d0e58b-f89f-4237-84ab-b82077342359
    status: active
    token_uuid: 13428362-5458-4dad-b14b-8d0d4d648f8c
    updated: '2025-08-04T10:09:10'
    valid_for_sharegroup_uuid: e1d0e58b-f89f-4237-84ab-b82077342359
  type: dict
"""

if __name__ == "__main__":
    module.run()
