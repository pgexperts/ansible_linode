#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module contains the functionality for the Consumer Image Share Group info module.
This module allows a consumer to retrieve information about the Image Share Group a specific
Image Share Group Token gives access to."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    consumer_image_share_group_info as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_info import (
    InfoModule,
    InfoModuleParam,
    InfoModuleResult,
)
from ansible_specdoc.objects import FieldType
from linode_api4 import ImageShareGroupToken

module = InfoModule(
    primary_result=InfoModuleResult(
        field_name="image_share_group",
        field_type=FieldType.dict,
        display_name="Image Share Group",
        docs_url="https://techdocs.akamai.com/linode-api/reference/get-sharegroup-by-token",
        samples=docs.result_consumer_image_share_group_samples,
        get=lambda client, params, _current=None: (
            client.load(ImageShareGroupToken, params["token_uuid"])
            .get_sharegroup()
            .__dict__
        ),
    ),
    params=[
        InfoModuleParam(
            display_name="Token",
            name="token_uuid",
            type=FieldType.string,
        )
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
module: consumer_image_share_group_info
notes: []
options:
  token_uuid:
    description:
    - The ID of the Token for this resource.
    required: true
    type: str
requirements:
- python >= 3
short_description: Get info about a Linode Image Share Group.
"""
EXAMPLES = r"""
- name: Get info about an Image Share Group by a Consumer's Token UUID
  linode.cloud.consumer_image_share_group_info:
    token_uuid: 1433863e-16a4-47b5-b829-ac0f35c13278
"""
RETURN = r"""
image_share_group:
  description: The returned Image Share Group.
  returned: always
  sample:
  - created: '2025-04-14T22:44:02'
    description: Group of base operating system images and engineers used for CI/CD
      pipelines and infrastructure automation
    id: 1
    is_suspended: false
    label: DevOps Base Images
    updated: '2025-04-14T22:44:03'
    uuid: 1533863e-16a4-47b5-b829-ac0f35c13278
  type: dict
"""

if __name__ == "__main__":
    module.run()
