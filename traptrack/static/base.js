/**
 * TrapTrack - shared JS utilities
 */

/**
 * Catch form: toggle catch detail fields based on strikes value.
 * Used by both catch/add.html and catch/edit.html.
 */
function onStrikesChange(value) {
    const strikes = parseInt(value, 10);
    const noCatchInfo = document.getElementById("no_catch_info");
    const catchFields = document.getElementById("catch_fields");
    const speciesSelect = document.getElementById("species_id");
    const sexSelect = document.getElementById("sex");
    const maturitySelect = document.getElementById("maturity");

    if (strikes === 0 || isNaN(strikes)) {
        noCatchInfo.style.display = "block";
        catchFields.style.display = "none";
        speciesSelect.value = "";
        sexSelect.value = "";
        maturitySelect.value = "";
    } else {
        noCatchInfo.style.display = "none";
        catchFields.style.display = "block";
    }
}

/**
 * Catch form: toggle bait field based on rebaited value.
 * Used by both catch/add.html and catch/edit.html.
 */
function onRebaitedChange(value) {
    const noBaitInfo = document.getElementById("no_bait_info");
    const baitField = document.getElementById("bait_field");
    const baitSelect = document.getElementById("bait_id");

    if (value === "false") {
        noBaitInfo.style.display = "block";
        baitField.style.display = "none";
        baitSelect.value = "";
    } else {
        noBaitInfo.style.display = "none";
        baitField.style.display = "block";
    }
}

/**
 * Initialise date-range filter validation on a filter form.
 * @param {string} fromId   - id of the Date From input
 * @param {string} toId     - id of the Date To input
 * @param {string} errorId  - id of the error message element
 */
function initDateRangeFilter(fromId, toId, errorId) {
    const df = document.getElementById(fromId);
    const dt = document.getElementById(toId);
    const err = document.getElementById(errorId);
    if (!df || !dt || !err) return;

    const today = new Date().toISOString().split('T')[0];
    df.max = today;
    dt.max = today;

    function validate() {
        if (df.value && dt.value && df.value > dt.value) {
            dt.classList.add('is-invalid');
            err.style.display = 'block';
            return false;
        }
        dt.classList.remove('is-invalid');
        err.style.display = 'none';
        return true;
    }

    df.addEventListener('change', validate);
    dt.addEventListener('change', validate);
    df.closest('form').addEventListener('submit', function (e) {
        if (!validate()) e.preventDefault();
    });
}
