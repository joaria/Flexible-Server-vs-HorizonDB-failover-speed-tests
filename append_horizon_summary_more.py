from docx import Document

filename = r'C:\github\HorizonTests\flexdb_failover_summary.docx'
summary = Document(filename)

summary.add_heading('Summary of Results', level=2)
summary.add_paragraph(
    'HorizonDB follow-up run (10-minute workload) experienced a short outage starting at 2026-08-06 15:26:37, with all workers reconnecting by 15:26:38 and observable progress resuming at 15:26:47. The driver recorded 4 operational errors at the moment of failover; transaction throughput resumed and continued to completion. Overall, the measured outage window was ~10 seconds with a ~20 second recovery window between the last pre-failover progress update and the first post-recovery progress update.'
)

summary.add_heading('Conclusion', level=2)
summary.add_paragraph(
    'HorizonDB documents that its failover behavior benefits from a replica-promotion and connection-redirect architecture (fast leader promotion and lightweight recovery paths), which reduces the time required to resume client activity after a primary outage. This architectural design aligns with the observed faster failover and automatic client reconnection during the test, explaining the shorter disruption and quick recovery in the HorizonDB run.'
)

summary.save(filename)
print(filename)
