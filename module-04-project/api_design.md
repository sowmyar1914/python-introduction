The App: Study Tracker
Study Tracker helps students record their study sessions, set weekly goals for each course, and see how much progress they have made. I designed it so students can manage their own courses and study records while keeping their activity private. The app calculates progress from logged sessions, which helps students see where they need to spend more time.

Proposed base URL: https://api.example.com/v1 (design only). Paths below are relative to this base. Request and response bodies use JSON. Resource IDs are positive integers.
Section 1 — Resources
Resource	Key attributes (type)
Students	id (integer), name (string), email (string), timezone (string), created_at (datetime)
Courses	id (integer), student_id (integer), name (string), description (string), archived (boolean)
Study sessions	id (integer), student_id (integer), course_id (integer), started_at (datetime), duration_minutes (integer), notes (string)
Goals	id (integer), student_id (integer), course_id (integer), week_start (date), target_hours (number)
Passwords are accepted only during registration/login and are stored as salted password hashes. They never appear in a response. Progress is calculated from sessions and goals, so I do not need another table for it.
Section 2 — Relationships
- Student ↔ Course (one-to-many): A student creates several personal courses. Each course belongs to one student.
- Student ↔ Study session (one-to-many): A student logs many sessions. Each session has one owner.
- Course ↔ Study session (one-to-many): Each session belongs to one of the student's courses.
- Student ↔ Goal (one-to-many): A student sets multiple weekly goals.
- Course ↔ Goal (one-to-many): A course can have a different goal each week. Only one goal is allowed for a given course and week.
```mermaid
erDiagram
    STUDENT ||--o{ COURSE : owns
    STUDENT ||--o{ STUDY_SESSION : logs
    STUDENT ||--o{ GOAL : sets
    COURSE ||--o{ STUDY_SESSION : includes
    COURSE ||--o{ GOAL : has
```
My design decision: I made courses private to each student. Two students may both create a Python course, but each has independent notes, sessions and weekly goals. This avoids the need for a shared enrollment table in the first version and makes ownership checks easy to understand. If the app later supports shared classes, I could add enrollments as a many-to-many relationship.

All child records must belong to the same student as their course. The database enforces that association. Deleting a course that has sessions or goals returns 409. Students can archive courses instead to preserve their history. Account deletion removes that student's courses, sessions and goals in a transaction.
Section 3 — Endpoints
All protected routes require a JWT. "Owner" means the authenticated student owns the resource. Standard successful DELETE responses return 204 with no body. List routes return 200 with a paginated collection.
Method	URI	Description	Access	Success
POST	/students	Register student	Public	201
GET	/students	List students	Admin	200
GET	/students/{id}	View profile	Owner or admin	200
PATCH	/students/{id}	Update profile fields	Owner	200
DELETE	/students/{id}	Delete account and its records	Owner	204
POST	/auth/token	Login and issue access token	Public	200
POST	/courses	Create personal course	Student	201
GET	/courses	List own courses	Student	200
GET	/courses/{id}	View course details	Owner	200
PATCH	/courses/{id}	Update or archive course	Owner	200
DELETE	/courses/{id}	Delete unused course	Owner	204
POST	/study_sessions	Log a study session	Student	201
GET	/study_sessions	List own sessions	Student	200
GET	/study_sessions/{id}	View one session	Owner	200
PATCH	/study_sessions/{id}	Update selected session fields	Owner	200
DELETE	/study_sessions/{id}	Delete session	Owner	204
GET	/study_sessions?course_id=3&from=2026-12-14&to=2026-12-21	Filter sessions	Student	200
POST	/goals	Set weekly course goal	Student	201
GET	/goals	List own goals	Student	200
GET	/goals/{id}	View a goal	Owner	200
PATCH	/goals/{id}	Update a goal	Owner	200
DELETE	/goals/{id}	Delete goal	Owner	204
GET	/students/{id}/progress?week_start=2026-12-14	View weekly progress per course	Owner	200
There are 22 distinct method/path combinations plus the explicit filtering example (23 table entries). Each of the four resources has full CRUD using PATCH for partial updates.

Collection responses use {"items": [...], "page": 1, "per_page": 20, "total": 1}. The defaults are page 1 and 20 records per page with a maximum of 100. Filtering supports course_id (integer), from (date, inclusive), and to (date, exclusive) on study_sessions. Dates are interpreted in the student's timezone. A valid search with no matches returns 200 and an empty items list. Sessions are sorted by started_at descending, then ID descending. Invalid query values return 400.

Session and goal ownership and IDs are assigned by the server. A PATCH accepts one or more editable fields, validates the resulting record, and leaves other fields unchanged. Student ID and ownership cannot be edited. Goals must be unique by course and week. Archived courses remain readable but may not receive new sessions or goals.
Section 4 — Request/Response Schemas
All examples use fictional IDs. Datetime values use ISO 8601 with a timezone offset. The server stores timestamps in UTC.
POST /study_sessions — Create a new session
Requires authentication. The server derives student_id from the token.
Request field	Type	Required	Validation
course_id	integer	Yes	Existing, owned, active course
started_at	datetime	Yes	Valid timestamp with timezone, not in the future
duration_minutes	integer	Yes	1–1440; session end must not be later than now
notes	string	No	Maximum 1000 characters; defaults to empty string
Request body
{
  "course_id": 3,
  "started_at": "2026-12-14T18:00:00-06:00",
  "duration_minutes": 90,
  "notes": "Practiced REST API requests."
}
Success response (201)

The response contains the request fields plus id (integer) and student_id (integer). started_at is normalized to UTC, notes is always present, and the Location header points to /v1/study_sessions/17.
{
  "id": 17,
  "student_id": 1,
  "course_id": 3,
  "started_at": "2026-12-15T00:00:00Z",
  "duration_minutes": 90,
  "notes": "Practiced REST API requests."
}
POST /goals — Set a weekly goal
Request field	Type	Required	Validation
course_id	integer	Yes	Existing, owned, active course
week_start	date	Yes	YYYY-MM-DD, a Monday
target_hours	number	Yes	Greater than 0 and at most 168, precision up to two decimals
Request body
{
  "course_id": 3,
  "week_start": "2026-12-14",
  "target_hours": 5
}
Success response (201)

The response adds id (integer) and student_id (integer). Location points to /v1/goals/8. A duplicate course/week goal returns 409 Conflict.
{
  "id": 8,
  "student_id": 1,
  "course_id": 3,
  "week_start": "2026-12-14",
  "target_hours": 5
}
GET /study_sessions/{id} — Get one session
Request schema: id is a required positive integer path parameter. No request body. Requires an owner's JWT.

Response (200)

The response uses the same full session schema as POST /study_sessions (id and student_id integers, course_id integer, started_at datetime, duration_minutes integer, notes string).
{
  "id": 17,
  "student_id": 1,
  "course_id": 3,
  "started_at": "2026-12-15T00:00:00Z",
  "duration_minutes": 90,
  "notes": "Practiced REST API requests."
}
GET /students/{id}/progress — View weekly progress
Request schema: id (required positive integer), week_start (optional Monday date in the student's timezone, defaults to current week's Monday). No request body. The authenticated student must own the profile.

Response (200)
Field	Type	Description
student_id	integer	Student's ID
week_start	date	Monday of the selected week
courses	array	Progress entries per course with a goal or logged session
courses[].course_id	integer	Course ID
courses[].course_name	string	Course name
courses[].target_hours	number or null	Weekly goal, if set
courses[].studied_minutes	integer	Sum of session durations
courses[].progress_percent	number or null	Percentage of target reached, rounded to one decimal
courses[].goal_met	boolean or null	True when target is reached
{
  "student_id": 1,
  "week_start": "2026-12-14",
  "courses": [
    {
      "course_id": 3,
      "course_name": "Python",
      "target_hours": 5,
      "studied_minutes": 90,
      "progress_percent": 30.0,
      "goal_met": false
    }
  ]
}
The example assumes one 90-minute session and a five-hour goal. Progress is 90 / (5 × 60) × 100 = 30%. The weekly period is Monday through the following Monday, using the student's timezone. A session counts toward the week containing its start time. Progress can exceed 100%. With no goal, target_hours, progress_percent and goal_met are null. Courses with a goal and no sessions show zero progress.
Section 5 — Authentication
Endpoint	Authentication	Notes
POST /students	No	Creates a new student account
POST /auth/token	No	Accepts email and password, returns an access token
GET /courses	Yes	Only returns the signed-in student's courses
POST /study_sessions	Yes	Only the student's active course
GET /students/{id}/progress	Yes	Student may access only their own progress
DELETE /study_sessions/{id}	Yes	Only the session's creator
All other resource routes	Yes	Enforce the access policy in Section 3
Auth method and rationale

I chose JWT authentication because the client can send a signed access token with each request. After the student logs in, the server returns a short-lived token with the student ID and role. I would use a 15-minute expiration and have the student login again when it expires.
Authorization: Bearer <access_token>
The API validates the signature, issuer, audience, expiration and account status, then checks ownership on each protected request. The server obtains the student ID from the verified token and never trusts an ID supplied by the client to assign ownership. Admins may list student accounts and view profiles, but study sessions, courses, goals and progress remain private to their owners. Responses do not expose passwords. All access is over HTTPS.

For registration the client sends name (string), email (string, unique), password (string, minimum 12 characters), and timezone (IANA timezone string). The response includes id, name, email, timezone and created_at. Login accepts email and password and returns access_token (string), token_type (string, bearer) and expires_in (integer, seconds). Invalid credentials return 401.
Section 6 — Error Responses for POST /study_sessions
This is the most important endpoint because the progress calculation depends on accurate study records. The following are the defined application responses for this endpoint.
Status code	When it occurs
201 Created	Session saved successfully
400 Bad Request	Malformed JSON or invalid request syntax
401 Unauthorized	Missing, expired or invalid token
403 Forbidden	Account is disabled or has no student access
404 Not Found	Course does not exist or belongs to another student; prevents disclosure of private course IDs
409 Conflict	Course is archived
415 Unsupported Media Type	Request body is not application/json
422 Unprocessable Content	Valid JSON with failed field validation, such as zero duration or invalid timestamp
429 Too Many Requests	Request rate limit exceeded
500 Internal Server Error	Unexpected server failure
503 Service Unavailable	Temporary service or database outage
The following JSON error shape is used consistently. code and message are strings. details is an optional array of objects containing field and message strings.
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Please correct the session details.",
    "details": [
      {
        "field": "duration_minutes",
        "message": "Duration must be between 1 and 1440 minutes."
      }
    ]
  }
}
A 401 includes a WWW-Authenticate: Bearer header. A 429 includes Retry-After when available. Error responses do not expose stack traces or credentials. Session creation verifies course ownership and state in the same transaction as the insert, so failures cannot leave incomplete records.
takeaways

The hardest decision was choosing how to store weekly goals and calculate progress. I decided to keep goals separate from sessions so that a student can change a target without losing their study history. I also chose to calculate progress from the original session records rather than storing a separate progress number that might become outdated. This gives the developer clear rules for what should happen when users edit or delete a session.