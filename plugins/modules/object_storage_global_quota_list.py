#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to list Object Storage global quotas."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    object_storage_global_quota_list as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
)

module = ListModule(
    result_display_name="Object Storage Global Quotas",
    result_field_name="object_storage_global_quotas",
    endpoint_template="/object-storage/global-quotas",
    result_docs_url="https://techdocs.akamai.com/linode-api/reference/get-object-storage-global-quotas",  # pylint: disable=line-too-long
    result_samples=docs.result_object_storage_global_quotas_samples,
    examples=docs.specdoc_examples,
    disable_filters=True,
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
- List Object Storage Global Quotas.
module: object_storage_global_quota_list
notes: []
options:
  count:
    description:
    - The number of Object Storage Global Quotas to return.
    - If undefined, all results will be returned.
    required: false
    type: int
requirements:
- python >= 3
short_description: List Object Storage Global Quotas.
"""
EXAMPLES = r"""
- name: List all Object Storage global quotas for the current account
  linode.cloud.object_storage_global_quota_list: null
"""
RETURN = r"""
object_storage_global_quotas:
  description: The returned Object Storage Global Quotas.
  elements: dict
  returned: always
  sample:
  - - description: Current number of access keys per account
      has_usage: true
      quota_id: keys
      quota_limit: 100
      quota_name: Number of Access Keys
      quota_type: keys
      resource_metric: key
  type: list
"""

if __name__ == "__main__":
    module.run()
