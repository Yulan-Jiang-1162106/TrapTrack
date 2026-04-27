# TrapTrack (Flask + PostgreSQL)
*TO READ THIS FILE IN VS CODE:  
View > Command Palette > Markdown: Open Preview to the Side (type this in the box)*

---

TrapTrack is a role-based web application for managing predator-control operations.
It supports Admin, Operator, and Observer users with different permissions and workflows.

## What This Application Does

### Admin
- Log in
- View the admin dashboard
- Manage all users with role and status controls
- Create, edit, activate, and retire trap lines
- Create, view, activate, and retire traps
- Manage species, catch status, and bait type reference data
- View line details, operator assignments, and trap placement maps
- Change profile details and password

### Operator
- Log in
- View the operator dashboard
- View assigned trap lines
- View line details for assigned lines
- Add new trap catch records
- Edit trap catch records they created
- View catch record details
- Record incidental sightings
- Edit incidental sightings they created
- Change profile details and password

### Observer
- Log in
- View the observer dashboard
- View all active trap lines
- View trap line details in read-only mode
- Browse trap catch records
- Filter catch records
- View catch record graphs and summaries
- Export filtered catch records to CSV
- Browse incidental sightings
- View trap, line, and species knowledge pages
- Change profile details and password


## Tech Stack
- Python 3
- Flask
- PostgreSQL
- Jinja2 templates + Bootstrap


## Project Structure

### HTML Pages Classification (by feature flow)

#### 1. Public Pages
- `home.html` - Public landing page
- `login.html` - Login page
- `signup.html` - Observer registration page

#### 2. Shared User Pages
- `userbase.html` - Shared layout/navbar/footer for logged-in users
- `profile.html` - User profile view and edit page
- `change_password.html` - Password update page
- `access_denied.html` - Permission denied page
- `result.html` / `result_generic.html` - Generic success/failure result pages

#### 3. Admin Pages
- `admin_home.html` - Admin dashboard
- `admin_users.html` - User management list
- `admin_user_profile.html` - Individual user profile for admin review
- `admin_lines.html` - Trap line management list
- `admin_line_detail.html` - Trap line detail page
- `admin_create_line_map.html` - Trap line creation with map support
- `admin_edit_line_map.html` - Trap line editing with map support
- `line_assignments.html` - Operator assignment page for lines
- `admin_species.html` - Species management page
- `admin_catch_status.html` - Catch status management page
- `admin_bait_type.html` - Bait type management page

#### 4. Trap Pages
- `trap/list.html` - Trap list page
- `trap/add.html` - Trap creation page
- `trap/edit.html` - Trap editing page
- `trap/view.html` - Trap detail page

#### 5. Catch Record Pages
- `catch/list.html` - Catch record list with filters and CSV export
- `catch/add.html` - Add catch record form
- `catch/edit.html` - Edit catch record form
- `catch/detail.html` - Catch record detail page
- `catch/graphs.html` - Catch record charts and summaries

#### 6. Sighting Pages
- `sighting/list.html` - Incidental sighting list
- `sighting/add.html` - Add incidental sighting form
- `sighting/edit.html` - Edit incidental sighting form
- `sighting/detail.html` - Incidental sighting detail page

#### 7. Operator Pages
- `operator_home.html` - Operator dashboard
- `operator_lines.html` - Assigned line list
- `operator_line_detail.html` - Assigned line detail page

#### 8. Observer Pages
- `observer_home.html` - Observer dashboard
- `observer_lines.html` - Observer line list
- `observer_line_detail.html` - Observer line detail page

#### 9. Knowledge Pages
- `trap_knowledge.html` - Trap knowledge page
- `lines_knowledge.html` - Trap line knowledge page
- `species_knowledge.html` - Species knowledge page


## Route Classification

#### 1. Public Routes
| Route | Method | Description |
|-------|--------|-------------|
| `/` | GET | Public home page |
| `/index` | GET | Public home/index page |
| `/login` | GET/POST | Login |
| `/signup` | GET/POST | Register new observer account |
| `/logout` | GET | Logout current user |

#### 2. Shared User Routes
| Route | Method | Description |
|-------|--------|-------------|
| `/profile` | GET | View current user profile |
| `/profile/edit` | GET/POST | Edit current user profile |
| `/profile/<int:user_id>/edit` | GET | Prevent editing another user's profile directly |
| `/change-password` | GET/POST | Change current user password |
| `/access_denied` | GET | Permission denied page |

#### 3. Admin Routes
| Route | Method | Description |
|-------|--------|-------------|
| `/admin/home` | GET | Admin dashboard |
| `/admin/users` | GET | User management list |
| `/users/<int:user_id>/profile` | GET | View individual user profile |
| `/admin/users/<int:user_id>/status` | POST | Change user active status |
| `/admin/users/<int:user_id>/role` | POST | Change user role |
| `/admin/lines` | GET | Trap line list |
| `/admin/lines/create` | GET/POST | Create trap line |
| `/admin/lines/<int:line_id>` | GET | Trap line detail |
| `/admin/lines/<int:line_id>/edit` | GET/POST | Edit trap line |
| `/admin/lines/<int:line_id>/deactivate` | POST | Deactivate trap line |
| `/admin/lines/<int:line_id>/activate` | POST | Activate trap line |
| `/admin/lines/<int:line_id>/operators/add` | POST | Assign operator to line |
| `/admin/lines/<int:line_id>/operators/<int:user_id>/remove` | POST | Remove operator from line |
| `/admin/line-assignments` | GET | Admin line assignment page |
| `/admin/traps/create` | GET/POST | Create trap |
| `/admin/traps/<int:trap_id>` | GET | Trap detail |
| `/admin/traps/<int:trap_id>/retire` | POST | Retire trap |
| `/admin/traps/<int:trap_id>/activate` | POST | Activate trap |
| `/admin/species` | GET | Species management list |
| `/admin/species/add` | POST | Add species |
| `/admin/species/<int:species_id>/edit` | POST | Edit species |
| `/admin/species/<int:species_id>/retire` | POST | Retire species |
| `/admin/species/<int:species_id>/activate` | POST | Activate species |
| `/admin/catch-statuses` | GET | Catch status management list |
| `/admin/catch-statuses/add` | POST | Add catch status |
| `/admin/catch-statuses/<int:status_id>/edit` | POST | Edit catch status |
| `/admin/catch-statuses/<int:status_id>/retire` | POST | Retire catch status |
| `/admin/catch-statuses/<int:status_id>/activate` | POST | Activate catch status |
| `/admin/bait-types` | GET | Bait type management list |
| `/admin/bait-types/add` | POST | Add bait type |
| `/admin/bait-types/<int:bait_id>/edit` | POST | Edit bait type |
| `/admin/bait-types/<int:bait_id>/retire` | POST | Retire bait type |
| `/admin/bait-types/<int:bait_id>/activate` | POST | Activate bait type |

#### 4. Trap Routes
| Route | Method | Description |
|-------|--------|-------------|
| `/trap/` | GET | Trap list |
| `/trap/list/<int:line_id>` | GET | Trap list for one line |
| `/trap/view/<int:trap_id>` | GET | Trap detail |
| `/trap/add` | GET/POST | Add trap |
| `/trap/edit/<int:trap_id>` | GET/POST | Edit trap |
| `/trap/retire/<int:trap_id>` | POST | Retire trap |
| `/trap/restore/<int:trap_id>` | POST | Activate trap |
| `/trap/suggest-code/<int:line_id>` | GET | Suggest trap code |
| `/trap/line-map/<int:line_id>` | GET | Load line map data |

#### 5. Catch Record Routes
| Route | Method | Description |
|-------|--------|-------------|
| `/catch` | GET | Catch record list |
| `/catch/add` | GET/POST | Add catch record |
| `/catch/<int:catch_id>` | GET | Catch record detail |
| `/catch/<int:catch_id>/edit` | GET/POST | Edit catch record |
| `/catch/graphs` | GET | Catch charts and summaries |
| `/catch/download-csv` | POST | Download filtered catch records as CSV |
| `/api/traps` | GET | Load traps for selected line in catch form |

#### 6. Sighting Routes
| Route | Method | Description |
|-------|--------|-------------|
| `/sighting` | GET | Sighting list |
| `/sighting/add` | GET/POST | Add incidental sighting |
| `/sighting/<int:sighting_id>` | GET | Sighting detail |
| `/sighting/<int:sighting_id>/edit` | GET/POST | Edit incidental sighting |

#### 7. Operator Routes
| Route | Method | Description |
|-------|--------|-------------|
| `/operator/home` | GET | Operator dashboard |
| `/operator/lines` | GET | Assigned line list |
| `/operator/lines/<int:line_id>` | GET | Assigned line detail |

#### 8. Observer Routes
| Route | Method | Description |
|-------|--------|-------------|
| `/observer/home` | GET | Observer dashboard |
| `/observer/lines` | GET | Observer line list |
| `/observer/lines/<int:line_id>` | GET | Observer line detail |

#### 9. Knowledge Routes
| Route | Method | Description |
|-------|--------|-------------|
| `/knowledge/traps` | GET | Trap knowledge page |
| `/knowledge/species` | GET | Species knowledge page |
| `/knowledge/linees` | GET | Line knowledge page |


## Setup and Configuration

### 1. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
pip install --no-cache-dir shapely
```

If you see a PostgreSQL driver import error (`psycopg2`), install:

```bash
pip install psycopg2-binary
```

### 3. Create database and tables

Use PostgreSQL to run:

```sql
\i pukeko_create.sql
```

### 4. Populate test data

```sql
\i pukeko_populate.sql
```

### 5. Configure database connection

This project currently reads database settings from:

- `traptrack/connect_pa.py` by default
- `traptrack/connect.py` only if `APP_ENV=local` is set

In `traptrack/__init__.py`, the default value is:

```python
app_env = os.environ.get("APP_ENV", "pythonanywhere")
```

So for local development, either:

- edit `traptrack/connect_pa.py`, or
- create `traptrack/connect.py` and run with:

```bash
export APP_ENV=local
```

Use your own PostgreSQL values for:

```python
dbuser = "postgres"
dbpass = "your_password"
dbhost = "127.0.0.1"
dbport = 15080
dbname = "pukeko"
```

### 6. Run the application

```bash
python3 run.py
```

The application runs at:

```text
http://127.0.0.1:9527
```


## Test Accounts

These sample accounts may be available if `pukeko_populate.sql` has been loaded.

| username | role | note | password |
|-------|--------|-------------|
| `alice` | Admin | Sample admin account | 12345678!Q |
| `david` | Admin | Sample admin account | LeaderPassword123! |
| `charlie` | Operator | Sample operator account | 12345678!!Q |
| `dana` | Operator | Sample operator account | 87654321!Q |
| `mike` | Observer | Sample observer account | 192837yt! |
| `nina` | Observer | Sample observer account | 091827yt! |

The populate file stores hashed passwords, so use the team-provided test password list if your project documentation includes it.


## Security and Access Control Notes
- Passwords are stored as bcrypt hashes.
- Role checks are enforced in route handlers.
- Admin-only pages are restricted to admin users.
- Operators can only edit catch records and sightings they own.
- Observers have read-only access to browsing and reporting features.


## GenAI Acknowledgement

Generative AI tools were used during the development of this project.

I used ChatGPT (https://chatgpt.com/) to assist with:
- Clarifying: generating explanations and examples for Flask/PostgreSQL implementation issues.
- Structure and organisation: suggesting implementation steps for role-based features.
- Debugging support: identifying likely causes of runtime, template, route, and database errors and proposing fixes.

The following prompts were input into ChatGPT (representative examples):
- “Fix Flask/Jinja route build error in shared navbar.”
- “Refactor CSV export so it downloads by filter conditions.”


I used AI as a support tool for coding, debugging, explanation, and documentation refinement. Final decisions, testing, and integration into the project were completed manually.
