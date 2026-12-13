Event Ticket Booking System
Incubyte Software Craftsperson Internship Assessment

Developer: Mayank Patel
Education: MCA, Gujarat University
Submission status: Partial submission (backend only)
Development approach: AI-generated implementation
1. Project Overview
The Event Ticket Booking System is an assessment project intended to provide a platform for discovering events, booking tickets, managing seat availability and cancelling bookings.

The original assessment requires a full-stack application. This submission focuses on the backend portion and represents my first exploration of web application development using AI tools.
2. Assessment Objective
The assessment aims to evaluate REST API development, database persistence, authentication, business logic, frontend development, test-driven development (TDD), clean coding practices, version control and transparent AI usage.
3. Current Project Status
I have developed the backend using AI-generated code and decided to submit the existing implementation without adding further functionality. The required React and Tailwind frontend has not been completed. Therefore, this is not a complete full-stack submission.

The final backend functionality, test coverage and compliance with all business rules have not been independently verified for this README.
4. Technology Stack
Technology	Purpose	Status
Python	Backend programming	Used during development
FastAPI	REST API framework	Used during development
Pytest	Automated testing	Used during development
Git	Version control	Used during development
SQLite	Persistent database	Planned; confirm final configuration
SQLAlchemy	Database integration	Planned; confirm final dependencies
Uvicorn	Application server	Planned execution method; confirm final setup
JWT	Token-based authentication	Intended mechanism; confirm implementation
React and Tailwind CSS	Frontend	Not completed


Refer to the final backend dependency file and configuration for exact packages and versions.
5. Backend Features and Assessment Requirements
The following table describes the required API scope, not a certification that every endpoint is implemented or working.
Method	Endpoint	Purpose
POST	/api/auth/register	Register a user
POST	/api/auth/login	Authenticate a user
POST	/api/events	Create an event (admin)
GET	/api/events	Retrieve upcoming events
GET	/api/events/search	Search and filter events
PUT	/api/events/{id}	Update an event (admin)
DELETE	/api/events/{id}	Delete an event (admin)
POST	/api/events/{id}/book	Book tickets
POST	/api/events/{id}/add-seats	Add seats (admin)
GET	/api/bookings/me	Retrieve personal bookings
POST	/api/bookings/{id}/cancel	Cancel a booking


Earlier development logs show a health-check endpoint (/api/health) and authentication-related source files and tests. The final status of each endpoint must be checked against the current source code and OpenAPI documentation.
Required Business Rules
- Event codes must be unique.
- Ticket quantities must be positive whole numbers and must not exceed available seats.
- Past events cannot be booked.
- Successful bookings must store the user, event, ticket quantity, total price, booking time and status.
- Only the booking owner may cancel before the event starts.
- Cancellation must restore seats and must not be performed twice.
These are assessment requirements; their final implementation and correctness remain to be verified.
6. Application Architecture
The intended backend architecture separates API request handling, validation, business logic and database persistence.
```mermaid
flowchart TD
    A[API Client / Swagger UI] --> B[FastAPI Backend]
    B --> C[Authentication and Authorization]
    B --> D[Event and Booking Logic]
    C --> E[Database Layer]
    D --> E
    E --> F[Persistent Database]
```
This diagram describes the intended design rather than an independently audited architecture.
7. Project Structure
The following partial structure is based on earlier development records. Additional files may exist in the final repository.
EventBookingIncubyte/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── security.py
│   │   └── routers/
│   │       └── auth.py
│   └── tests/
│       ├── conftest.py
│       ├── test_auth.py
│       └── test_helth.py
└── README.md
8. Installation and Setup
The following are the expected local setup commands for the Python/FastAPI backend. Confirm the final dependency file, environment variables and database initialization requirements before running.
Prerequisites
- Python (development environment used Python 3.11.9)
- pip
- Git
Windows PowerShell
Open a terminal in the repository root:
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
The installation command assumes the final repository includes backend/requirements.txt. Any required environment variables must be configured locally. Do not commit secrets or credentials.
9. Running the Backend
From the backend directory with the virtual environment activated:
python -m uvicorn app.main:app --reload
Expected local server address: http://127.0.0.1:8000

The command has not been verified against the final repository for this README.
10. API Documentation
FastAPI normally provides interactive API documentation at:
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- OpenAPI schema: http://127.0.0.1:8000/openapi.json
Once the server is running, use the generated documentation to inspect the actual registered endpoints and their request and response schemas.
11. Testing and TDD
The assessment emphasizes meaningful automated tests and the Red-Green-Refactor development cycle:
1. Red: Write a test that fails for the expected reason.
2. Green: Implement the functionality required to pass the test.
3. Refactor: Improve the implementation while preserving behaviour.
Run the test suite from the backend directory:
python -m pytest -v
Test Results
An earlier authentication RED-stage log recorded 7 collected tests, with 1 passed, 6 failed and 1 warning. This was an intermediate development run, not the final test result.

Final test results and coverage have not been verified for this README. No claim of a fully passing test suite or complete TDD compliance is made. The final test report should be generated from an actual execution of the current repository.
12. Screenshots
No final application screenshots have been verified for this documentation. The frontend is incomplete. Actual Swagger UI and test execution screenshots may be included as supporting backend evidence if available.
13. My AI Usage
Tools Used
ChatGPT was used for project planning, technology selection, explanations, development guidance and documentation. The backend implementation was generated using AI tools.
How I Used AI
My existing experience is primarily in mobile application development, and I was unfamiliar with practical web development before attempting this assessment. I relied extensively on AI to approach the unfamiliar backend technology stack and generate the implementation.

I did not independently write the backend code. I do not present this submission as evidence of independent proficiency in backend or full-stack development.
Reflection
This experience made me reflect on the difference between producing software with AI and possessing the knowledge required to independently design, implement, test and maintain it.

AI helped me approach technologies outside my existing experience. However, generating code is not equivalent to understanding it. I recognise that I need to strengthen my practical knowledge and become more independent in technical decision-making, debugging and implementation.

I believe AI should support learning and problem-solving rather than replace the development of fundamental engineering skills.
Conversation History and Co-authorship
The assessment requires complete original AI conversations in the root prompts/ directory or as public share links recorded there. Every assessment-related session must be included without summarisation or conversion, except for permitted redactions of credentials, personal information and local file paths.

AI-assisted commits must include the required co-author trailer, for example:
Co-authored-by: ChatGPT <AI@users.noreply.github.com>
The completeness of the conversation archive and final commit history must be verified before submission.
14. Additional Documentation
The following are intended documentation locations. Links should be activated only after the corresponding files or directories have been created:
- backend/README.md — Backend setup and technical documentation
- docs/API_DOCUMENTATION.md — API reference
- docs/DATABASE_DESIGN.md — Database design
- docs/KNOWN_LIMITATIONS.md — Requirement comparison and limitations
- docs/LEARNING_JOURNEY.md — Personal learning reflection
- AI_USAGE.md — Detailed AI usage disclosure
- prompts/ — Complete original AI conversation history
- reports/ — Actual test reports
15. Known Limitations
- The required React and Tailwind frontend is incomplete.
- The backend implementation was AI-generated rather than independently written.
- Final endpoint behaviour, security, database integrity and test coverage have not been independently verified for this documentation.
- Complete compliance with the required TDD workflow and Git history has not been established.
- This submission does not satisfy all requirements of the original full-stack assessment.
16. About the Developer
I am Mayank Patel, currently pursuing a Master of Computer Applications at Gujarat University. My primary technical background and hands-on experience are in Android and mobile application development.

My existing skills include Java, Kotlin, XML, Firebase, SQLite and programming fundamentals. I have worked on mobile application projects involving real-time location tracking, geofencing, emergency alerts and database integration.

Before attempting this assessment, I had no practical experience in full-stack web development, FastAPI, React or REST API development. I attempted this challenge because I was curious about unfamiliar technologies and wanted to explore software development beyond mobile applications.
17. Future Learning Goals
I would like to develop practical knowledge in the following areas:
- REST API development and backend architecture
- Database design and transaction management
- Authentication and authorization
- Test-driven development and automated testing
- Clean code, SOLID principles and software design patterns
- React and frontend development
- Independent debugging and problem-solving
- Responsible AI-assisted software development
18. Why Incubyte?
I am interested in Incubyte because of its emphasis on software craftsmanship, test-driven development, clean code and continuous learning.

Coming from a mobile application development background, I see this internship as an opportunity to expand my technical knowledge and learn modern software engineering practices through practical experience, mentorship and constructive feedback.

I understand that an internship also requires initiative, programming fundamentals and a willingness to contribute. I hope to bring my existing mobile development experience, curiosity and openness to learning while gradually becoming a more capable and independent software engineer.

I acknowledge the limitations of this submission and appreciate the opportunity to attempt a challenge outside my existing area of expertise.
Mayank Patel
MCA Student | Mobile Application Development | Aspiring Software Engineer