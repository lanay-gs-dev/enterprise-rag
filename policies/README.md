# Reading the S3 policy examples

Each JSON file describes permissions. Read the statement ID (Sid), allowed operation (Action), target (Resource) and any prefix condition together. Listing a bucket and reading an object are separate permissions.

| Example | What to check |
| --- | --- |
| [Public readers](rag-public-readers-s3-read.json) | List and read the public prefix. The label describes a document category, not anonymous internet access. |
| [Internal readers](rag-internal-readers-s3-read.json) | Compare the public and internal prefixes with the public reader example. |
| [Content owners](rag-content-owners-s3-access.json) | Raw documents can be uploaded and read. Rejected documents have a separate read permission. |
| [Engineers](rag-engineers-s3-admin.json) | Object permissions include deletion. The policy does not grant every AWS administrative action. |

These examples do not establish which policies are deployed. The local Python demo filters metadata and does not consult these files.
