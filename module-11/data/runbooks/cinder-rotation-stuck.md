# Cinder: notebook key rotation left half done

Removing a member from a sealed notebook triggers a rotation. The owner's replica generates a new notebook key, wraps it for each remaining member and re-encrypts the notes in batches. Our only role is to store the results and track progress in `rotation_state`.

If the owner's replica goes offline mid-rotation, the notebook stays in `rotating`. Notes already re-encrypted are readable only by members who have received the new wrapped key. Members whose wrap has not been uploaded yet get a decryption failure on those notes and can still read the others.

`nimctl cinder rotation show <notebook-id>` reports batches done and members wrapped.

Resolution: the owner's replica must come back online with the notebook unlocked. It resumes by itself. No other replica can finish the job, and the server cannot.

A rotation stuck for more than seven days raises a banner for the owner.
