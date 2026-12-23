# Moodle 5.3 plugins

| Plugin | Install in | Purpose |
| --- | --- | --- |
| `local_agenticassessor` | `public/local/agenticassessor` | Sends a student's answers to the service and lets teachers read the conversation |
| `aiprovider_agenticassessor` | `public/ai/provider/agenticassessor` | Lets Moodle's own text actions use the same service |

Both are licensed under the GNU General Public License, version 3 or later. See `LICENSE.txt` in each folder.

They are independent. Assessment needs only the first.

**Status:** alpha. Neither has been installed in a running site. The provider's classes were run against Moodle 5.3's base
classes with a stand-in for the network, and the local plugin with stand-ins for Moodle too. Start on a development site.

**Before real students:** add the page students and teachers use, PHPUnit tests, and export and deletion in the privacy provider.
