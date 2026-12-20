// Gym Management System - small client-side helpers.
(function () {
  "use strict";

  var PHONE_RE = /^\+?\d{10,15}$/;

  // 1. Confirmation popup on delete forms
  document.querySelectorAll("form[data-confirm]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      if (!window.confirm(form.dataset.confirm)) {
        event.preventDefault();
      }
    });
  });

  // 2. Registration form: check phone numbers and positive numbers before submit
  var regForm = document.getElementById("registration-form");
  if (regForm) {
    regForm.addEventListener("submit", function (event) {
      var problems = [];

      ["trainer_phone", "member_phone"].forEach(function (name) {
        var input = regForm.elements[name];
        if (input && !PHONE_RE.test(input.value.trim())) {
          problems.push("Enter a valid phone number for " + input.labels[0].textContent.trim() + " (10-15 digits).");
        }
      });

      ["price", "amount"].forEach(function (name) {
        var input = regForm.elements[name];
        if (input && !(parseFloat(input.value) > 0)) {
          problems.push(input.labels[0].textContent.trim() + " must be greater than zero.");
        }
      });

      var age = regForm.elements["age"];
      if (age && !(parseInt(age.value, 10) > 0)) {
        problems.push("Age must be a positive number.");
      }

      if (problems.length) {
        event.preventDefault();
        window.alert(problems.join("\n"));
      }
    });
  }
})();
