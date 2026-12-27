#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to retrieve info about Linode Firewalls Settings for the account."""

from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    firewall_settings as docs_parent,
)
from ansible_collections.linode.cloud.plugins.module_utils.doc_fragments import (
    firewall_settings_info as docs,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_common_info import (
    InfoModule,
    InfoModuleResult,
)
from ansible_specdoc.objects import (
    FieldType,
)
from linode_api4 import FirewallSettings

module = InfoModule(
    examples=docs.specdoc_examples,
    primary_result=InfoModuleResult(
        display_name="Firewall Settings",
        field_name="firewall_settings",
        field_type=FieldType.dict,
        docs_url="https://techdocs.akamai.com/linode-api/reference/get-firewall-settings",
        samples=docs_parent.result_firewall_settings_samples,
        get=lambda client, _: client.load(FirewallSettings, None)._raw_json,
    ),
    attributes=[],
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
- Get info about a Linode Firewall Settings.
module: firewall_settings_info
notes: []
options: {}
requirements:
- python >= 3
short_description: Get info about a Linode Firewall Settings.
"""
EXAMPLES = r"""
- name: Update the default firewall settings
  linode.cloud.firewall_settings_info: {}
"""
RETURN = r"""
firewall_settings:
  description: The returned Firewall Settings.
  returned: always
  sample:
  - default_firewall_ids:
      linode: 123456
      nodebalancer: 123456
      public_interface: 123456
      vpc_interface: 123456
  type: dict
"""

if __name__ == "__main__":
    module.run()
