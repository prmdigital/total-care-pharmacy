# Total Care Pharmacy website

Plain HTML, CSS and JavaScript. Upload the `public` folder to any web host.

- Change phone, address, hours, form address and web address: `src/config.py`
- Change service pages: `src/services.py`. Articles and home questions: `src/pages.py`. Other pages: `src/build.py`
- Photos: `src/photos` (from Unsplash, free licence, except `switching`, `neighbours`, `doorstep` and `walking`, which were made with Canva AI and do not show real staff or customers; `switching` was then extended with Adobe. `counsel` is Adobe Stock 570392786, free collection). To swap one, save your own picture under the same file name, 1200 x 900 (other heights are listed in `HIGH` in `src/build.py`). Small copies are made by the build (needs Pillow).
- Home page film: `src/video` (`hero` for computers, `hero-small` for phones, each with a still .jpg)
- Rebuild after any change: `python src/build.py`
- Check the site: `python tests/check.py` (needs Playwright and Chrome). Compare wording with CityMed: `python tests/originality.py`

## Before launch
0. Set `PREVIEW = False` in `src/config.py` so search engines can list the site.
1. Fill in the hours and `BASE_URL` in `src/config.py`.
2. Set `FORM_ENDPOINT` to a secure service suited to health information. Until then, the form pages show a call-us panel instead. Setting it switches the forms on.
3. Have a pharmacist confirm every service, price and coverage statement.
4. Have the privacy and terms pages reviewed for BC privacy law.
5. Have First Nations community members or an advisor review the artwork, wording and land acknowledgement. Confirm who drew the logo eagle.
