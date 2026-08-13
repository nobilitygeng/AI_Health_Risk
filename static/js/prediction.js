/* ==========================================================
   prediction.js — shared helpers for all 4 health-check forms
   ========================================================== */

/** Toggle a submit button between idle and loading state */
function setSubmitLoading(btn, isLoading, idleLabel = 'Prediksi Sekarang') {
  btn.disabled = isLoading;
  btn.innerHTML = isLoading
    ? `<span class="spinner-inline me-2"></span>Memproses...`
    : idleLabel;
}

/** Show/clear a Bootstrap-style inline field error */
function setFieldError(inputEl, message) {
  inputEl.classList.add('is-invalid-custom');
  const feedback = inputEl.parentElement.querySelector('.invalid-feedback-custom');
  if (feedback) feedback.textContent = message;
}
function clearFieldError(inputEl) {
  inputEl.classList.remove('is-invalid-custom');
}

/**
 * Validate a form's required fields generically.
 * Returns true if valid; otherwise flags each invalid field and returns false.
 */
function validateRequiredFields(formEl) {
  let valid = true;
  formEl.querySelectorAll('[required]').forEach((input) => {
    clearFieldError(input);
    const value = input.value;
    if (value === null || value === '' ) {
      setFieldError(input, 'Wajib diisi.');
      valid = false;
      return;
    }
    if (input.type === 'number') {
      const num = Number(value);
      if (Number.isNaN(num)) {
        setFieldError(input, 'Harus berupa angka.');
        valid = false;
      } else if (input.min !== '' && num < Number(input.min)) {
        setFieldError(input, `Minimal ${input.min}.`);
        valid = false;
      } else if (input.max !== '' && num > Number(input.max)) {
        setFieldError(input, `Maksimal ${input.max}.`);
        valid = false;
      }
    }
  });
  return valid;
}

/** Show a dismissible API error box inside a container */
function showApiError(containerEl, message, title = 'Terjadi kesalahan.') {
  containerEl.innerHTML = `
    <div class="alert-api-error d-flex align-items-start gap-2" role="alert">
      <i class="bi bi-exclamation-triangle-fill mt-1"></i>
      <div>
        <strong>${escapeHtml(title)}</strong><br>
        ${escapeHtml(message)}
      </div>
    </div>`;
  containerEl.style.display = 'block';
}
function clearApiError(containerEl) {
  containerEl.innerHTML = '';
  containerEl.style.display = 'none';
}

/**
 * Collect a form's fields into a plain object.
 * Numeric inputs are coerced to Number so the JSON body matches
 * the contract's numerical_features types.
 */
function collectFormData(formEl, numericFieldNames = []) {
  const data = {};
  new FormData(formEl).forEach((value, key) => {
    data[key] = numericFieldNames.includes(key) ? Number(value) : value;
  });
  return data;
}
