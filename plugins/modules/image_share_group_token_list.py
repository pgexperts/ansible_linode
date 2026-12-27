#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to list Image Share Group Tokens."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    image_share_group_token_list as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
)

module = ListModule(
    result_display_name="Image Share Group Tokens",
    result_field_name="image_share_group_tokens",
    endpoint_template="/images/sharegroups/tokens",
    result_docs_url="https://techdocs.akamai.com/linode-api/reference/get-user-tokens",
    result_samples=docs.result_image_share_group_tokens_samples,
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
- List and filter on Image Share Group Tokens.
module: image_share_group_token_list
notes: []
options:
  count:
    description:
    - The number of Image Share Group Tokens to return.
    - If undefined, all results will be returned.
    required: false
    type: int
  filters:
    description:
    - A list of filters to apply to the resulting Image Share Group Tokens.
    elements: dict
    required: false
    suboptions:
      name:
        description:
        - The name of the field to filter on.
        - Valid filterable fields can be found [here](https://techdocs.akamai.com/linode-api/reference/get-user-tokens).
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
    - The order to list Image Share Group Tokens in.
    required: false
    type: str
  order_by:
    description:
    - The attribute to order Image Share Group Tokens by.
    required: false
    type: str
requirements:
- python >= 3
short_description: List and filter on Image Share Group Tokens.
"""
EXAMPLES = r"""
- name: List all of the Image Share Group Tokens for the current Linode Account
  linode.cloud.image_share_group_token_list: {}
"""
RETURN = r"""
image_share_group_tokens:
  description: The returned Image Share Group Tokens.
  elements: dict
  returned: always
  sample:
  - - created: '2025-08-04T10:09:09'
      expiry: '2025-08-04T10:09:11'
      label: example-token
      sharegroup_label: example-sharegroup
      sharegroup_uuid: e1d0e58b-f89f-4237-84ab-b82077342359
      status: active
      token_uuid: 13428362-5458-4dad-b14b-8d0d4d648f8c
      updated: '2025-08-04T10:09:10'
      valid_for_sharegroup_uuid: e1d0e58b-f89f-4237-84ab-b82077342359
  type: list
"""

if __name__ == "__main__":
    module.run()
