# Delight MVP completion plan

## Already in place

- Django storefront with product listing/detail pages and admin-managed products
- Registration, OTP login, and customer profile pages
- Session cart with add, update, remove, and totals
- Checkout form that stores delivery details, order items, and a price snapshot
- Customer order history and Django admin status controls
- Environment-based settings, local console email, dependency list, README, and Git ignore rules
- OTP binding/expiry/attempt limits and safe text rendering for chatbot messages
- Refreshed homepage with working Home, Shop, Offers, product, and cart links; responsive product cards and collections
- Added About and Contact pages; the contact form validates and sends messages through the configured email backend
- Added descriptions for the original products and five sample products with matching catalogue images
- Added an idempotent `seed_demo_products` command so catalogue content can be restored after a fresh database setup
- Added read-only product JSON endpoints with name/description search and JSON 404/405 responses
- Captured storefront, product detail, cart, About, and Contact screenshots for the portfolio README
- Django system check and migration check pass; all 14 tests pass, including four API tests
- Browser smoke check passed for the storefront, product page, and cart add/remove flow
- Django system check passes after the new pages were added

## Finish the MVP

1. **Verify the app in the browser:** check login, OTP, profile, checkout, order history, and the new product API.
2. **Prepare the portfolio:** review screenshots and README; confirm secrets, database files, and uploaded media are excluded from Git.
3. **GitHub and demo readiness:** review the final file list, configure a safe demo deployment, then publish from the user's own GitHub account when ready.

## Current constraint

Python 3.13 and dependencies are installed in `.venv`. The original database and uploaded media are restored for local use and remain excluded from Git. Start the local development server from the project folder when you want to preview the latest changes.
