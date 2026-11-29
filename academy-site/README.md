# Azure Automation Academy

Independent learning hub for joshirohit.com.

## Preview
Open index.html locally in a browser or serve this directory with `python -m http.server 8000`.

## Deployment
Keep the existing Azure and network portfolios intact. For GitHub Pages, use a dedicated deployment workflow that uploads only academy-site, or publish this directory in a separate website repository. Configure Pages before setting a custom domain. Verify domain ownership and follow GitHub's current DNS instructions before changing GoDaddy records. Do not overwrite unrelated DNS records. HTTPS must be enabled after DNS validation.

## Editorial standards
Each lesson should include prerequisites, plain-language explanation, runnable examples, expected output, troubleshooting, costs, permissions, cleanup and official references. Distinguish tested examples from illustrative code. Never publish customer details, secrets, Terraform state, or real production configurations. Use synthetic lab examples and least privilege.

## Status
Seven introductory examples are included. Cloud examples have not been executed against a live subscription. Advanced paths are planned rather than complete. No production DNS or hosting changes have been made.
