# Retrospective — TokenWise

## 1. What decision did I make, and why?

One of the first decisions I made was choosing the technology stack for TokenWise. I decided to use React for the frontend, FastAPI for the backend, and Supabase PostgreSQL for the database. Since I already had experience working with these technologies, I felt more comfortable using them rather than spending time learning an entirely new stack within the six-day deadline.

I wanted to keep the frontend and backend separate so that the project would be easier to understand, manage and maintain. React handles the user interface, while FastAPI takes care of the calculations, request validation and communication with external services. Supabase stores the reports, leads and other necessary information.

Another important decision was to keep the cost calculations independent of AI. I used AI only to understand the user's workload description and convert it into structured information. The actual calculations are handled by the backend using defined pricing and calculation rules.

Although this approach required additional work during integration and deployment, it helped me maintain a clear project structure. If I were to build this project again, I would still choose the same technology stack but start configuring the database and deployment environment much earlier.

## 2. What was the hardest obstacle, and how did I handle it?

One of the most challenging parts of this project was getting the application to work properly with external services, particularly Supabase and OpenAI.

While implementing AI workload extraction, I had to consider more than just connecting an API key. I needed to make sure that users could not make unlimited requests and that the application would not exceed the daily AI spending limit of $5. I implemented request limits, input validation and a manual input option so that users could continue using the application even if the AI service failed.

Another major issue occurred after deployment. The application was unable to save reports to Supabase and returned a 503 error. Although the backend was running, the database connection was failing. I checked the environment variables, database permissions, connection URL and backend logs. Eventually, the issue was identified as an SSL certificate configuration problem.

After configuring the required certificate and updating the production environment, the database connection worked successfully. I was then able to generate, save and retrieve reports from the live application.

This experience helped me understand the importance of checking logs and identifying the actual cause of an error instead of repeatedly changing the code without knowing what was wrong.

## 3. What did I learn?

The biggest thing I learned from this project was that completing the code does not mean the application is ready for users. There are many other things to consider, including testing, security, deployment, database configuration and the overall user experience.

Initially, I focused mainly on implementing the required features. As the project progressed, I started understanding why it was important to test each feature separately and then check whether all the features worked together.

I also learned the difference between automated testing and live integration testing. Automated tests helped me check the application's logic and error handling, but I still needed to manually verify whether Supabase, OpenAI and Resend worked correctly in production.

By the end of the development process, 74 backend tests and 33 frontend tests passed successfully. I also completed the production build and verified the live application. Both the landing page and optimizer met the required Mobile Lighthouse scores.

Apart from the technical aspects, working on the business documents helped me understand that a product should solve an actual problem. Having several features does not automatically make a product useful. Understanding the target audience, their requirements and their willingness to use the product is equally important.

## 4. What would I improve next time?

If I were to start this project again, the first thing I would change is how I manage deployment. I would deploy a basic version of the application during the initial stages instead of waiting until most of the features were completed.

During this project, several issues appeared when I started working with the production environment. These included incorrect deployment URLs, database connectivity problems and SSL certificate configuration. Starting deployment earlier would have given me more time to understand and resolve these issues.

I would also improve my testing process. There were occasions when frontend tests and builds could not run because of the Windows `spawn EPERM` error. Although this issue was eventually resolved by running the checks outside the restricted environment, it delayed verification.

Another area I would improve is customer research. I spent most of my time working on the technical implementation and documentation. Next time, I would start talking to potential users before completing the product. Their feedback could help me decide which features are genuinely useful and which ones are unnecessary.

I would also maintain the build log and documentation alongside development instead of reviewing everything near the submission deadline. This would make it easier to remember the decisions I made, the problems I faced and what I learned each day.

## 5. What are my concrete next steps?

My immediate goal is to complete the remaining submission requirements and make sure the project is properly documented. This includes reviewing the README, capturing application screenshots, recording a demo video and checking that the GitHub repository contains all the required files.

I also need to complete the customer conversations to understand whether TokenWise addresses a real problem for developers and businesses using LLM APIs. Their feedback would help me identify areas where the application could be improved.

From a technical perspective, I would like to improve the accuracy of model recommendations. Currently, the model quality tiers are based on provider information and engineering judgment. In the future, I would like to evaluate different models using actual workloads and benchmark results before making stronger quality comparisons.

I would also continue reviewing model availability and pricing because LLM providers frequently introduce new models and change their prices.

Overall, TokenWise gave me an opportunity to work on a complete product rather than just an individual frontend or backend feature. It involved development, testing, deployment, documentation and business planning. I would like to apply what I learned from this experience to future projects and improve both my technical skills and my understanding of product development.
