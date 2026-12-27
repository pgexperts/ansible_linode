#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows Consumers to list the Images in an Image Share Group a specific
Image Share Group Token gives access to."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    consumer_image_share_group_image_list as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
    ListModuleParam,
)
from ansible_specdoc.objects import FieldType

module = ListModule(
    result_display_name="Image Share Group Images",
    result_field_name="image_share_group_images",
    endpoint_template="/images/sharegroups/tokens/{token_uuid}/sharegroup/images",
    result_docs_url=(
        "https://techdocs.akamai.com/linode-api/reference/"
        "get-sharegroup-images-by-token"
    ),
    result_samples=docs.result_consumer_image_share_group_images_samples,
    examples=docs.specdoc_examples,
    params=[
        ListModuleParam(
            display_name="Token",
            name="token_uuid",
            type=FieldType.string,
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
- List and filter on Image Share Group Images.
module: consumer_image_share_group_image_list
notes: []
options:
  count:
    description:
    - The number of Image Share Group Images to return.
    - If undefined, all results will be returned.
    required: false
    type: int
  filters:
    description:
    - A list of filters to apply to the resulting Image Share Group Images.
    elements: dict
    required: false
    suboptions:
      name:
        description:
        - The name of the field to filter on.
        - Valid filterable fields can be found [here](https://techdocs.akamai.com/linode-api/reference/get-sharegroup-images-by-token).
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
    - The order to list Image Share Group Images in.
    required: false
    type: str
  order_by:
    description:
    - The attribute to order Image Share Group Images by.
    required: false
    type: str
  token_uuid:
    description:
    - The parent Token for the Image Share Group Images.
    required: true
    type: str
requirements:
- python >= 3
short_description: List and filter on Image Share Group Images.
"""
EXAMPLES = r"""
- name: List all of the Image Share Group Images for the specified Token UUID
  linode.cloud.consumer_image_share_group_image_list:
    token_uuid: 9e64b99e-92f7-4c7b-a616-8f622fffb94c
"""
RETURN = r"""
image_share_group_images:
  description: The returned Image Share Group Images.
  elements: dict
  returned: always
  sample:
  - - capabilities:
      - cloud-init
      - distributed-sites
      created: '2025-08-04T10:07:59'
      created_by: null
      deprecated: true
      description: Official Debian Linux image for server deployment
      eol: '2025-12-31T18:13:44.756Z'
      expiry: '2025-12-31T18:13:44.756Z'
      id: shared/1
      image_sharing:
        shared_by:
          sharegroup_id: 123
          sharegroup_label: DevOps Base Images
          sharegroup_uuid: 8d64b99e-92f7-4c7b-a616-8f622fffb94c
          source_image_id: private/15
        shared_with: null
      is_public: true
      is_shared: none
      label: Linux Debian
      regions:
      - region: us-iad
        status: available
      size: 256
      status: available
      tags:
      - repair-image
      - fix-1
      total_size: 256
      type: shared
      updated: null
      vendor: string
  type: list
"""

if __name__ == "__main__":
    module.run()
