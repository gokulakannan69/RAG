import os
import shutil

ROLES = [
    "CEO",
    "VP",
    "Director",
    "General Manager",
    "Department Manager",
    "Team Lead",
    "Senior Developer",
    "Mid-Level Developer",
    "Junior Developer",
    "Intern"
]

# High-fidelity corporate topics and content mapping
CORPORATE_DATA = {
    "CEO": [
        "CEO Strategic Initiative 2030: Expand secure global services to orbital communication arrays.",
        "CEO Operational Code: The authorization code for shield core systems is 'EMERALD_SHIELD_2026'.",
        "CEO M&A Brief: Secret talks initiated to acquire our primary SaaS operations competitor by Q4.",
        "CEO Board Memo: Target carbon-neutral datacenter offsets across all regional computing nodes.",
        "CEO Shareholder Address: Report a record 35% growth in secure multi-role vector database deployments.",
        "CEO Compensation Policy: Link executive management bonus packages directly to compliance certifications.",
        "CEO Geopolitical Advisory: Strategies to manage EU data compliance and localized RAG privacy vectors.",
        "CEO Capital Restructuring: Details on stock offerings to finance deep space quantum infrastructure.",
        "CEO Strategic Venture: Partnership plans with customized silicon manufacturers to build proprietary AI chips.",
        "CEO Core Mission Statement: Build trust as the global standard of high-security, high-reliability enterprise data."
    ],
    "VP": [
        "VP Executive Directive: Drive standard developer framework usage to net a 20% team speedup.",
        "VP Product Lifecycle Sync: Transition legacy capital towards automated support intelligence tooling.",
        "VP CapEx Management: Regional cap expenditures are strictly limited to $5,200,000 for this fiscal year.",
        "VP Executive Hierarchy: Maintain strict management reports with Directors and conduct monthly alignments.",
        "VP Global Staffing: Establish high-talent development hubs in Eastern Europe to diversify our technical depth.",
        "VP Enterprise Threat Model: Audit key SaaS integration vulnerabilities and implement zero-trust protocols.",
        "VP Diligence Matrix: Technical due diligence procedures for evaluate future engineering acquisitions.",
        "VP Disaster Planning: Formulate leadership delegation rules if major business operations are disrupted.",
        "VP Org Transition: Re-align departmental groups into cross-functional, stream-aligned business delivery teams.",
        "VP Quarterly Deck Prep: Compile regional key results and system scaling charts for the board presentation."
    ],
    "Director": [
        "Director Portfolio Overview: Oversight metrics for the primary software divisions: API, billing, auth, and analytics.",
        "Director Regional Setup: Consolidate distributed teams into three primary operational hubs for focus.",
        "Director Cloud Negotiation: Secure a new AWS enterprise discount to target an active 12% hosting spend reduction.",
        "Director Headcount Distribution: Allocate 60% of incoming engineering hires to Core Platform and Authentication teams.",
        "Director Retention Framework: Coordinate mid-year team equity review panels with HR to prevent core talent loss.",
        "Director Compliance Matrix: Track all development progress against key SOC2 Type II and GDPR rules.",
        "Director Audit Preparation: Internal SOC2 mock review begins next month; verify all systems checklists.",
        "Director IP Registry: Submit regional software patent filings to the central legal archive.",
        "Director Flex Workspace: Local guidelines allow engineering staff to work remotely up to three days per week.",
        "Director Availability Goals: Target a strict 99.95% availability metric across customer-facing API routes."
    ],
    "General Manager": [
        "GM Operational Budget: Overall facilities and regional office expenditures capped at $2,500,000.",
        "GM Workspace Expansion: Plan lease renewals and hot-desking options to support hybrid workforce scaling.",
        "GM Regional Talent Sourcing: Launch university partnerships to build high-potential local pipelines.",
        "GM Cross-Department KPI: Align customer success SLA targets with direct technical product updates.",
        "GM Supply Chain Baseline: Dual-source core office networking equipment to mitigate delivery lags.",
        "GM Local Compliance: Ensure regional offices align with environmental health and security rules.",
        "GM Vendor Evaluations: Audit building maintenance and facilities contracts every two years.",
        "GM Staffing Efficiency: Monitor desk allocation ratios to optimize real estate cost structures.",
        "GM Regional Offsite: Budget for team integration offsites is allocated at $100 per person.",
        "GM Client Experience: Maintain direct relations with our regional Tier-1 enterprise customers."
    ],
    "Department Manager": [
        "Manager Mid-Year Reviews: Complete annual personal performance evaluations in the HR system by July.",
        "Manager Team Expenditure: Standard operational team expenses are strictly capped at $45,000 per quarter.",
        "Manager Project Buffers: Maintain a 15% capacity cushion in sprints to account for unplanned hotfixes.",
        "Manager Recruiter Alignment: Request recruitment authorization for open backfills through HR and VP.",
        "Manager Promotion Merit: Merit salary adjustment proposals must align with the 3.5% department average.",
        "Manager Performance Support: Co-develop individual PIP plans with designated HR partners.",
        "Manager Contract Policy: Direct contractor engagements are restricted to 6 months before review.",
        "Manager Expense Approvals: Travel costs exceeding $1,500 must receive secondary VP authorization.",
        "Manager SaaS Seat Audits: Standardize and prune idle development software licenses monthly to save costs.",
        "Manager Team Building: Standard team dining and activity budgets are set at $75 per member."
    ],
    "Team Lead": [
        "Lead Execution Standards: Track team metrics via Sprint Velocity, Cycle Time, and Defect Escape Rates.",
        "Lead Agile Backlog: Coordinate bi-weekly sprint planning to map tasks directly to quarterly team OKRs.",
        "Lead Capacity Update: Keep team utilization and vacation calendars accurate in tracking software.",
        "Lead Incident Response: Follow the SLA escalations matrix for active P0/P1 production incidents.",
        "Lead Product Sync: Conduct weekly review sessions with Product Owners to groom the backlog.",
        "Lead Post-Mortem Standard: Complete comprehensive incident reports within 48 hours of outage resolution.",
        "Lead Deployment Windows: Production software releases occur on Tuesdays and Thursdays at low-traffic times.",
        "Lead Estimation Policy: Estimate features using Fibonacci story points; do not lock to hourly conversions.",
        "Lead Sprint Retrospective: Conduct team feedback sessions to surface operational bottlenecks.",
        "Lead Dependency Reviews: Audit external software package licenses for corporate usage safety."
    ],
    "Senior Developer": [
        "Senior Architectural Design: All core system modifications require an RFC document submitted to the guild.",
        "Senior API Target: Maintain database queries and API routes under a 150ms response ceiling.",
        "Senior Security Rules: Enforce strict token-based JWT validation for all inter-service communications.",
        "Senior DB Optimization: Review multi-column database indexes quarterly to prevent query degradation.",
        "Senior Infrastructure-as-Code: All cloud server setups must be defined in Terraform templates.",
        "Senior Code Review Policy: Focus PR reviews on design patterns, memory leak prevention, and scale.",
        "Senior Disaster Recovery: Target a 1-hour RPO and 4-hour RTO for database backup recoveries.",
        "Senior Technical Debt: Monitor and prioritize system tech debt in the weekly review backlog.",
        "Senior Tech Mentorship: Active seniors are expected to dedicate 15% of hours to developer mentoring.",
        "Senior Feature Deployment: Deploy major engine rewrites behind LaunchDarkly feature flags."
    ],
    "Mid-Level Developer": [
        "Mid-Level Dev Guidelines: Standard features must include comprehensive integration and unit tests.",
        "Mid-Level Database Rules: Avoid writing SELECT * queries. Explicitly request required columns only.",
        "Mid-Level Git Strategy: Keep commits atomic. Squash feature branch histories before merging.",
        "Mid-Level API Security: Always sanitize user inputs and parameterize DB queries to block injections.",
        "Mid-Level Refactoring: Modularize helper files if code logic repeats more than twice.",
        "Mid-Level Monitoring: Set custom alerts in Datadog for error spikes exceeding 1% on new services.",
        "Mid-Level Containerization: Keep Docker base images minimal to speed up pipeline build times.",
        "Mid-Level Caching Logic: Store semi-static lookups in Redis with a strict 24-hour expiration key.",
        "Mid-Level Review Process: Actively participate in checking peer PRs for style and correctness.",
        "Mid-Level Agile Updates: Keep ticket progress status active throughout the development sprint."
    ],
    "Junior Developer": [
        "Junior Dev Onboarding: Submit PRs for all feature changes; two approvals are mandatory before merge.",
        "Junior Build Process: Verify local linters and unit tests pass before pushing to the central repository.",
        "Junior Ticket Assignment: Junior devs will be assigned P3 and P4 bugs from the triage backlog.",
        "Junior Database Safety: Write access to database clusters is restricted. Use read-only database replicas.",
        "Junior Core Frameworks: Our standard system builds consist of FastAPI, TailwindCSS, and PostgreSQL.",
        "Junior API Styling: Design JSON API inputs and outputs strictly using RESTful design guidelines.",
        "Junior Styling Standards: Format all Python code with black and run flake8 before pushing code.",
        "Junior Log Hygiene: Always use JSON structured logging; never log user passwords or PII.",
        "Junior Support Shifts: Shadow senior developers during production support rotations.",
        "Junior Workspace Flow: Create feature branches using the standard feature/ticket-id naming format."
    ],
    "Intern": [
        "Intern Coffee Protocol: The kitchen coffee machine code is '1234' and it must be cleaned every Friday.",
        "Intern Desk Directory: Intern workspace is situated on the 2nd Floor, Wing B, near the developer bay.",
        "Intern Security Task: Finish the mandatory digital safety training within the first week.",
        "Intern Laptop Security: Never store live customer datasets on local intern machines; use sandbox databases.",
        "Intern Mentorship Link: Every intern is paired with a Senior Engineer for weekly review sessions.",
        "Intern Feedback Protocol: Complete and submit the HR experience survey on the 15th of every month.",
        "Intern Office Hours: Working schedule is strictly 9:00 AM to 5:00 PM unless lead signs off.",
        "Intern System Setup: Use the provided intern-bootstrap script to configure local development packages.",
        "Intern ID Policy: Green security badges must be worn visibly while on corporate premises.",
        "Intern Travel Stipend: Request monthly transport stipend claims before the 25th in the portal."
    ]
}

def generate_enterprise_documents():
    doc_dir = "documents"
    os.makedirs(doc_dir, exist_ok=True)
    
    count = 0
    for role in ROLES:
        docs = CORPORATE_DATA[role]
        
        for idx, content in enumerate(docs):
            filename = f"{doc_dir}/doc_{role.lower().replace(' ', '_')}_{idx+1}.txt"
            
            # Formulate robust corporate layout
            file_content = f"--- ENTERPRISE PROPRIETARY INFORMATION ---\n"
            file_content += f"CLASSIFICATION LEVEL: {role.upper()}\n"
            file_content += f"DOCUMENT REFERENCE: REF-{role.upper().replace(' ', '_')}-{idx+1:03d}\n"
            file_content += f"CATEGORY: {role} Core Operations\n"
            file_content += f"SYSTEM TIMESTAMP: 2026-05-18\n"
            file_content += f"-----------------------------------------\n\n"
            file_content += f"{content}\n\n"
            file_content += f"-----------------------------------------\n"
            file_content += f"NOTICE: Unauthorized distribution strictly prohibited. Access granted exclusively to {role} role.\n"
            
            with open(filename, "w", encoding="utf-8") as f:
                f.write(file_content)
            count += 1
            
    print(f"[GENERATE] Generated exactly {count} enterprise documents across {len(ROLES)} roles.")

if __name__ == "__main__":
    generate_enterprise_documents()
