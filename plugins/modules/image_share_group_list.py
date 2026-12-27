#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to list Image Share Groups."""

from typing import Dict

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    image_share_group_list as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
)
from ansible_specdoc.objects import FieldType, SpecField


def custom_field_resolver(params: Dict[str, str]) -> Dict[str, str]:
    """
    Resolves the appropriate endpoint based on the 'image_id' parameter.

    :param params: The parameters passed to the module.

    :returns: The appropriate documentation and examples.
    """
    if params.get("image_id"):
        return {
            "endpoint_template": f"/images/{params.get('image_id')}/sharegroups",
        }
    return {
        "endpoint_template": "/images/sharegroups",
    }


module = ListModule(
    result_display_name="Image Share Groups",
    result_field_name="image_share_groups",
    endpoint_template="/images/sharegroups",
    result_docs_url="https://techdocs.akamai.com/linode-api/reference/get-sharegroups",
    result_samples=docs.result_image_share_groups_samples,
    examples=docs.specdoc_examples,
    custom_options={
        "image_id": SpecField(
            type=FieldType.string,
            description=[
                "Specifies the private image ID to list share groups for.",
                "If provided, only share groups containing the specified image will be returned.",
            ],
            required=False,
        ),
    },
    custom_field_resolver=custom_field_resolver,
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
- List and filter on Image Share Groups.
module: image_share_group_list
notes: []
options:
  count:
    description:
    - The number of Image Share Groups to return.
    - If undefined, all results will be returned.
    required: false
    type: int
  filters:
    description:
    - A list of filters to apply to the resulting Image Share Groups.
    elements: dict
    required: false
    suboptions:
      name:
        description:
        - The name of the field to filter on.
        - Valid filterable fields can be found [here](https://techdocs.akamai.com/linode-api/reference/get-sharegroups).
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
  image_id:
    description:
    - Specifies the private image ID to list share groups for.
    - If provided, only share groups containing the specified image will be returned.
    required: false
    type: str
  order:
    choices:
    - desc
    - asc
    default: asc
    description:
    - The order to list Image Share Groups in.
    required: false
    type: str
  order_by:
    description:
    - The attribute to order Image Share Groups by.
    required: false
    type: str
requirements:
- python >= 3
short_description: List and filter on Image Share Groups.
"""
EXAMPLES = r"""
- name: List all of the Image Share Groups for the current Linode Account
  linode.cloud.image_share_group_list: {}
- name: List all of the Image Share Groups that contain a specific private image
  linode.cloud.image_share_group_list:
    image_id: private/12345
"""
RETURN = r"""
image_share_groups:
  description: The returned Image Share Groups.
  elements: dict
  returned: always
  sample:
  - - created: '2025-04-14T22:44:02'
      description: Group of base operating system images and engineers used for CI/CD
        pipelines and infrastructure automation
      expiry: null
      id: 1
      images_count: 0
      is_suspended: false
      label: DevOps Base Images
      members_count: 0
      updated: null
      uuid: 1533863e-16a4-47b5-b829-ac0f35c13278
  type: list
"""

if __name__ == "__main__":
    module.run()
