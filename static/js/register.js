const role = document.getElementById("role");
const doctorFields = document.getElementById("doctor-fields");

function showDoctorFields() {
  const isDoctor = role.value === "doctor";
  doctorFields.classList.toggle("d-none", !isDoctor);
  doctorFields.disabled = !isDoctor;
}

role.addEventListener("change", showDoctorFields);
showDoctorFields();
