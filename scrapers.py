GET_LINK_JS = """el => {
    const a = el.matches('a[href]') ? el : (el.querySelector('a[href]') || el.closest('a[href]'));
    return a ? a.href : null;
}"""

def collect_job_descriptions(company, job_items, search_url):
    job_descriptions = []
    normalized_search_url = search_url.strip().rstrip("/")
    for item in job_items:
        text = company + ": " + item.inner_text()
        raw_link = item.evaluate(GET_LINK_JS)
        job_link = (
            raw_link.strip()
            if raw_link and raw_link.strip().rstrip("/") != normalized_search_url
            else None
        )
        job_descriptions.append((text, job_link, search_url))

    return job_descriptions

def get_google_jobs(page, location="Finland", job_title="Intern"):
    url = f"https://www.google.com/about/careers/applications/jobs/results?location={location}&q={job_title}"
    page.goto(url, wait_until="networkidle")
    
    jobs_ul = page.locator('h2:has-text("Jobs search results") ~ c-wiz ul').first
    jobs_ul.wait_for()

    job_items = jobs_ul.locator(":scope > li").all()    
    print(f"Found {len(job_items)} Google jobs.")

    return collect_job_descriptions("Google", job_items, url)

def get_microsoft_jobs(page, location="Finland", job_title="Intern"):
    url = f"https://apply.careers.microsoft.com/careers?query={job_title}&start=0&location={location}&sort_by=relevance&filter_include_remote=1&filter_include_relocation=0"
    page.goto(url, wait_until="networkidle")

    job_items = page.locator('div[aria-label="Job search results"] > div').all()
    print(f"Found {len(job_items)} Microsoft jobs.")

    return collect_job_descriptions("Microsoft", job_items, url)

def get_amd_jobs(page, location="Espoo", job_title="Intern"):
    url = f"https://careers.amd.com/careers-home/jobs?stretchUnit=MILES&stretch=10&location={location}&keywords={job_title}&sortBy=relevance&page=1"
    page.goto(url, wait_until="networkidle")

    job_items = page.locator("mat-expansion-panel-header").all()
    print(f"Found {len(job_items)} AMD jobs.")

    return collect_job_descriptions("AMD", job_items, url)

def get_nvidia_jobs(page, location="Finland", job_title="Intern"):
    url = f"https://jobs.nvidia.com/careers?query={job_title}&start=0&location={location}&sort_by=relevance&filter_include_remote=1&filter_include_relocation=0"
    page.goto(url, wait_until="networkidle")

    job_items = page.locator('div[aria-label="Job search results"] > div').all()
    print(f"Found {len(job_items)} Nvidia jobs.")

    return collect_job_descriptions("Nvidia", job_items, url)

def get_apple_jobs(page, location="finland-FINC", job_title="Intern"):
    url = f"https://jobs.apple.com/en-us/search?search={job_title}&sort=relevance&location={location}"
    page.goto(url, wait_until="networkidle")
    
    job_items = page.locator('ul[id="search-job-list"] > li').all()
    print(f"Found {len(job_items)} Apple jobs.")

    return collect_job_descriptions("Apple", job_items, url)


def get_amazon_jobs(page, location="FIN", job_title="Intern"):
    url = f"https://www.amazon.jobs/en/search?base_query={job_title}&country={location}"
    page.goto(url, wait_until="networkidle")
    
    job_items = page.locator("div.job-tile-lists > div").all()
    print(f"Found {len(job_items)} Amazon jobs.")

    return collect_job_descriptions("Amazon", job_items, url)

def get_netflix_jobs(page, location="Finland", job_title="Intern"):
    url = f"https://explore.jobs.netflix.net/careers?query={job_title}&location={location}&domain=netflix.com&sort_by=relevance&triggerGoButton=false"
    page.goto(url, wait_until="networkidle")
    
    job_items = page.locator("div.position-sidebar-scroll-handler div[role='list'] > div").all()
    print(f"Found {len(job_items)} Netflix jobs.")

    return collect_job_descriptions("Netflix", job_items, url)

SCRAPERS = [
    get_google_jobs,
    get_microsoft_jobs,
    get_amd_jobs,
    get_nvidia_jobs,
    get_apple_jobs,
    get_amazon_jobs,
    get_netflix_jobs,
]

def get_all_jobs(page):
    all_jobs = []
    for scraper in SCRAPERS:
        try:
            all_jobs += scraper(page)
        except Exception as e:
            print(f"{scraper.__name__} failed: {type(e).__name__}: {e}")

    return all_jobs
