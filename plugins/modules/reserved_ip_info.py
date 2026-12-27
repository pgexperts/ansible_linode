#!/usr/bin/python
# -*- coding: utf-8 -*-

"""This module allows users to retrieve information about a Linode reserved IP address."""

from __future__ import absolute_import, division, print_function

from typing import Any, Optional

import ansible_collections.linode.cloud.plugins.module_utils.doc_fragments.reserved_ip_info as docs
from ansible_collections.linode.cloud.plugins.module_utils.linode_common import (
    LinodeModuleBase,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_docs import (
    global_authors,
    global_requirements,
)
from ansible_collections.linode.cloud.plugins.module_utils.linode_helper import (
    filter_null_values,
)
from ansible_specdoc.objects import (
    FieldType,
    SpecDocMeta,
    SpecField,
    SpecReturnValue,
)
from linode_api4 import ReservedIPAddress

spec = {
    # Disable the default values
    "state": SpecField(type=FieldType.string, required=False, doc_hide=True),
    "label": SpecField(type=FieldType.string, required=False, doc_hide=True),
    "address": SpecField(
        type=FieldType.string,
        required=True,
        description=["The reserved IP address to retrieve information about."],
    ),
}

SPECDOC_META = SpecDocMeta(
    description=[
        "Get info about a Linode Reserved IP address.",
        "NOTE: Reserved IP feature may not currently be available to all users.",
    ],
    requirements=global_requirements,
    author=global_authors,
    options=spec,
    examples=docs.specdoc_examples,
    return_values={
        "reserved_ip": SpecReturnValue(
            description="The reserved IP address in JSON serialized form.",
            docs_url=(
                "https://techdocs.akamai.com/linode-api/reference/get-reserved-ip"
            ),
            type=FieldType.dict,
            sample=docs.reserved_ip_info_response_sample,
        ),
    },
)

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
- Get info about a Linode Reserved IP address.
- 'NOTE: Reserved IP feature may not currently be available to all users.'
module: reserved_ip_info
notes: []
options:
  address:
    description:
    - The reserved IP address to retrieve information about.
    required: true
    type: str
requirements:
- python >= 3
short_description: 'Get info about a Linode Reserved IP address. NOTE: Reserved IP
  feature may not currently be available to all users.'
"""
EXAMPLES = r"""
- name: Get info about a reserved IP address
  linode.cloud.reserved_ip_info:
    address: 192.0.2.141
  register: ip_info
"""
RETURN = r"""
reserved_ip:
  description: The reserved IP address in JSON serialized form.
  returned: always
  sample:
  - address: 192.0.2.141
    assigned_entity: null
    gateway: 192.0.2.1
    interface_id: null
    linode_id: null
    prefix: 24
    public: true
    rdns: ''
    region: us-east
    reserved: true
    subnet_mask: 255.255.255.0
    tags:
    - lb
    - prod
    type: ipv4
    vpc_nat_1_1: null
  type: dict
"""


class Module(LinodeModuleBase):
    """Module for getting info about a reserved IP address"""

    def __init__(self) -> None:
        self.module_arg_spec = SPECDOC_META.ansible_spec
        self.results = {"reserved_ip": None}

        super().__init__(
            module_arg_spec=self.module_arg_spec,
            required_one_of=[],
            mutually_exclusive=[],
        )

    def _get_reserved_ip(self, address: str) -> ReservedIPAddress:
        try:
            ip_addr = ReservedIPAddress(self.client, address)
            ip_addr._api_get()
            return ip_addr
        except Exception as exception:
            self.fail(
                msg="failed to get reserved IP address {0}: {1}".format(
                    address, exception
                ),
                exception=exception,
            )
            return None

    def exec_module(self, **kwargs: Any) -> Optional[dict]:
        """Entrypoint for reserved_ip_info module"""

        params = filter_null_values(self.module.params)

        address = params.get("address")
        ip_addr = self._get_reserved_ip(address)

        self.results["reserved_ip"] = ip_addr._raw_json

        return self.results


def main() -> None:
    """Constructs and calls the module"""
    Module()


if __name__ == "__main__":
    main()
