# Privacy policy

This policy covers the Fidem shop check plugin for Dify. Fidem's handling of the lookups the plugin sends is governed by Fidem's privacy policy at https://fidemcheck.com/privacy.html. Dify's handling of workspace data is governed by Dify's own policy.

## What the plugin stores

The plugin does not collect, store or log any data of its own. It keeps no files, uses no Dify persistent storage, sets no cookies and sends nothing to analytics services.

If you add a Fidem API key, Dify stores it as a secret plugin credential. The plugin sends it only in the `Authorization` header to `fidemcheck.com`, and never includes it in tool output or error messages.

## What is sent to Fidem

Every call goes over HTTPS to `fidemcheck.com`. No other service receives data from the plugin.

| When | Data sent | Why |
| --- | --- | --- |
| Saving an API key | The key, and one lookup of Fidem's fictitious demo shop | Check that the key works. |
| Check an online shop | The shop's domain (only the domain, even if a full URL was given), and the API key if one is set | Look up the shop. |

The plugin sends no Dify user identifiers, conversation history or prompts. It identifies itself as `dify-fidem/<version>` in the `User-Agent` header.

## What Fidem does with that data

According to Fidem's privacy policy, for each lookup Fidem keeps the domain, the date and the name of the program asking. The connection's IP address is used for one day, in memory, to apply the free daily limit, and is not stored. With an API key, Fidem also keeps the decision and a signed receipt of each check so you can download it and so it can count your monthly use. Fidem never sells this data. The full policy is at https://fidemcheck.com/privacy.html.

## What Dify can still retain

Dify's chat and workflow logs may keep tool inputs and outputs under the workspace's own settings. That retention belongs to Dify, not to this plugin.

## Contact

hola@fidemcheck.com. Source code: https://github.com/fidemcheck/fidem-dify-plugin
