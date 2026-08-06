from docx import Document

summary = Document()
summary.add_heading('Azure Flexible Server Failover Test Summary', level=1)
summary.add_paragraph(
    'Objective: Test failover time during active transactions on Azure PostgreSQL Flexible Server (flexdb) and compare the behavior against HorizonDB. '
    'This document summarizes the flexdb portion of the test for a reader with no prior context.'
)
summary.add_heading('Test Scope', level=2)
summary.add_paragraph(
    'This test targets Azure PostgreSQL Flexible Server connectivity and failover under a concurrent write workload. '
    'The workload driver executes repeated insert and update transactions against a test database while the server fails over to a standby instance.'
)
summary.add_heading('Key Files', level=2)
for name, desc in [
    ('run_workload.py', 'Python workload runner used to execute concurrent transactions and log progress.'),
    ('workload.sql', 'Original workload script representing the target transaction pattern.'),
    ('workload_failover_log.txt', 'Log file capturing runtime progress, failover markers, reconnect attempts, and recovery events.'),
    ('psql_test.ps1', 'PowerShell script for direct SQL connectivity verification using the working postgres user.'),
    ('run_workload_test.ps1', 'Short workload run wrapper using the verified working user credentials.'),
]:
    summary.add_paragraph(f'{name}: {desc}')
summary.add_heading('Test Procedure', level=2)
summary.add_paragraph(
    '1. Start the Python workload driver using the verified Azure PostgreSQL credentials.\n'
    '2. Confirm that transactions are flowing normally with periodic progress logs.\n'
    '3. Trigger an Azure PostgreSQL Flexible Server failover while the workload is running.\n'
    '4. Record the failover event in the log with a timestamped marker.\n'
    '5. Observe reconnect attempts and the point when transaction progress resumes.'
)
summary.add_heading('Observed Results', level=2)
summary.add_paragraph(
    'The workload was running successfully with user REDACTED_USER and no errors before failover. After failover, '
    'the log showed immediate connection loss and repeated reconnect failures. Recovery was observed when workers reconnected and progress resumed.'
)
summary.add_paragraph('Key timestamps from the log:')
summary.add_paragraph(
    '• Failover impact started around 2026-08-05 14:27:52.\n'
    '• Workers recovered between 2026-08-05 14:28:18 and 14:28:23.\n'
    '• Transaction progress resumed by 2026-08-05 14:28:24.'
)
summary.add_heading('Failover Duration', level=2)
summary.add_paragraph(
    'The effective disruption window was approximately 32 seconds from the first outage to resumed work. '
    'This measures the failover time while active PostgreSQL transactions were in flight on Azure Flexible Server.'
)
summary.add_heading('Conclusion', level=2)
summary.add_paragraph(
    'The flexdb workload driver successfully completed the failover test. The observed failover duration is about 32 seconds, '
    'and the retry logic in the driver enabled automatic reconnection and continuation of transaction processing after the server switched over.'
)
summary.add_paragraph(
    'This file documents the Azure Flexible Server portion of the comparative test against HorizonDB, focusing on the failover recovery time during active transactions.'
)
summary.save(r'C:\github\HorizonTests\flexdb_failover_summary.docx')
print(r'Created C:\github\HorizonTests\flexdb_failover_summary.docx')
