// SPDX-License-Identifier: GPL-2.0-only
#include <linux/init.h>
#include <linux/module.h>
static int __init jr_probe_init(void)
{
    pr_info("JR_SIGNED_MODULE_LOADED\n");
    return 0;
}
static void __exit jr_probe_exit(void) { }
module_init(jr_probe_init);
module_exit(jr_probe_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("JR disposable VM signature enforcement test");
