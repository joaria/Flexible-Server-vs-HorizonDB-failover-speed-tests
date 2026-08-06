from docx import Document

filename = r'C:\github\HorizonTests\flexdb_failover_summary.docx'
summary = Document(filename)

summary.add_heading('HorizonDB Follow-up Run', level=2)
summary.add_paragraph(
    'A follow-up failover test was executed against HorizonDB using the same workload driver and equivalent schema as the Azure Flexible Server test. '
    'The target database was horizon_failover on horizonjfap.bc5cc41d7408.eastus.horizondb.azure.com.'
)
summary.add_heading('Run Details', level=3)
summary.add_paragraph(
    'The HorizonDB workload started with 4 concurrent worker threads running for 10 minutes. '
    'The driver used the same transaction pattern as the original flex server test: insert into payment_txn and update account_lookup, with randomized account IDs in the same range.'
)
summary.add_heading('Failover Observation', level=3)
summary.add_paragraph(
    'The run progressed normally until 2026-08-06 15:26:37, when all workers encountered an SSL disconnect error: "unexpected eof while reading". '
    'All workers reconnected by 2026-08-06 15:26:38, and progress resumed on the next log interval at 2026-08-06 15:26:47.'
)
summary.add_paragraph(
    'Measured failover impact: the outage was roughly 10 seconds, and the recovery window was approximately 20 seconds from the last pre-failover progress update to the first post-recovery progress update.'
)
summary.add_heading('Result', level=3)
summary.add_paragraph(
    'The HorizonDB run completed with no fatal errors after the failover interruption. The worker retry logic recovered automatically and resumed transaction processing with four recorded operational errors at the moment of failover. '
    'This confirms that the same workload driver and schema can be used for a side-by-side comparison of failover behavior.'
)
summary.save(filename)
print(filename)
