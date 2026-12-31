# Your lessons

When something fails and takes more than one try to fix, add a page here using
[the page format](../process/write-a-kb-page.md), and list it in this section.

* [Small models skip pages](small-models-skip-pages.md) - A local model answers without opening the page it was told to read, or keeps reading and never answers
* [Ask small models small questions](ask-small-models-small-questions.md) - A local model keeps breaking extraction rules after they are reworded. Ask it smaller questions and let a script apply the rules.

# Deployment lessons from cc-harness

Adapted from another repo's real deploys. Not yet seen here.

* [First deploy on a new account](first-deploy-new-account.md) - Cloudflare error 10063 means the account has no workers.dev subdomain yet
* [Temporary deploy expires](temporary-deploy-expires.md) - A Cloudflare deploy made without an account is deleted after 60 minutes
* [Preview inherits no bindings](preview-inherits-no-bindings.md) - A Cloudflare preview returns 500 while local and production work
* [Skipped job skips the deploy](skipped-job-skips-deploy.md) - All checks pass on GitHub Actions but the production deploy never runs
* [Build cache committed](build-cache-committed.md) - A tool's cache folder ends up in a commit
* [Sandbox cannot reach the live site](sandbox-cannot-reach-site.md) - An agent gets a 403 or error 1042 from a site that works
