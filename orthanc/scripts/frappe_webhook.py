import os
import orthanc
import json
import urllib.request

FRAPPE_URL = os.getenv("FRAPPE_URL", "").rstrip("/")
# Сгенерируйте API Key и Secret для системного пользователя во Frappe и вставьте ниже:
API_TOKEN = f"{os.getenv('FRAPPE_API_KEY', '')}:{os.getenv('FRAPPE_API_SECRET', '')}"

def OnChange(changeType, level, resourceId):
    if changeType == orthanc.ChangeType.STABLE_STUDY:
        try:
            study_info = json.loads(orthanc.RestApiGet(f"/studies/{resourceId}"))
            tags = study_info.get("MainDicomTags", {})
            patient_tags = study_info.get("PatientMainDicomTags", {})

            payload = json.dumps({
                "orthanc_id": resourceId,
                "study_instance_uid": tags.get("StudyInstanceUID"),
                "accession_number": tags.get("AccessionNumber"),
                "modality": ",".join(tags.get("ModalitiesInStudy", [])),
                "study_description": tags.get("StudyDescription"),
                "study_date": tags.get("StudyDate"),
                "patient_id": patient_tags.get("PatientID"),
                "patient_name": patient_tags.get("PatientName")
            }).encode("utf-8")

            req = urllib.request.Request(
                FRAPPE_URL,
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"token {API_TOKEN}"
                },
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                orthanc.LogWarning(f"Frappe notified for study {resourceId}: {resp.status}")
        except Exception as e:
            orthanc.LogError(f"Frappe webhook error: {str(e)}")

orthanc.RegisterOnChangeCallback(OnChange)
