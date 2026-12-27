#!/usr/bin/python
# -*- coding: utf-8 -*-

"""List account users exempt from MFA enforcement."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    tfa_optional_user_list as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    tfa_optional_users as docs_parent,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_list import (
    ListModule,
)

module = ListModule(
    result_display_name="MFA-exempt users",
    result_field_name="tfa_optional_users",
    endpoint_template="/account/tfa-optional-users",
    result_docs_url="https://techdocs.akamai.com/linode-api/reference/get-tfa-optional-users",
    examples=docs.specdoc_examples,
    result_samples=docs_parent.result_tfa_optional_users_samples,
    description=[
        "List users exempt from multi-factor authentication (MFA) enforcement, "
        "regardless of the current account-wide enforcement policy."
    ],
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
- List users exempt from multi-factor authentication (MFA) enforcement, regardless
  of the current account-wide enforcement policy.
module: tfa_optional_user_list
notes: []
options:
  count:
    description:
    - The number of MFA-exempt users to return.
    - If undefined, all results will be returned.
    required: false
    type: int
requirements:
- python >= 3
short_description: List users exempt from multi-factor authentication (MFA) enforcement,
  regardless of the current account-wide enforcement policy.
"""
EXAMPLES = r"""
- name: List users exempt from MFA enforcement
  linode.cloud.tfa_optional_user_list: {}
"""
RETURN = r"""
tfa_optional_users:
  description: The returned MFA-exempt users.
  elements: dict
  returned: always
  sample:
  - - url: /account/users/example-user
      username: example-user
  type: list
"""

if __name__ == "__main__":
    module.run()
