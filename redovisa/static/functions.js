// replace comma with dot, remove whitespace and parse as float
function parseAmount(value) {
  return parseFloat(value.replace(",", ".").replace(/\s/g, ""));
}

function updateForm() {
  // calculate total amount
  var amounts = document.getElementsByClassName("amount");
  var total = 0;
  for (let i = 0; i < amounts.length; i++) {
    var value = parseAmount(amounts[i].value);
    if (value) total += value;
  }

  // ensure account is set where amount > 0
  var form = document.forms["expense"];
  var missing_required = false;
  for (let row = 0; row < amounts.length; row++) {
    var amount = parseAmount(form[row + ":" + "amount"].value);
    var account = form[row + ":" + "account"].value;
    var description = form[row + ":" + "description"].value;

    if (amount != 0 && (account == "" || description == ""))
      missing_required = true;
  }

  if (total == 0 || missing_required) {
    document.getElementById("submit").disabled = true;
  } else {
    document.getElementById("submit").disabled = false;
  }

  if (total < 0) {
    document.getElementById("total-label").innerHTML =
      "Totalsumma att betala in";
    document.getElementById("total").innerHTML = (-total).toFixed(2);
    document.getElementById("recipient_account").required = false;
    document.getElementById("recipient_account_row").style.display = "none";
    document.getElementById("clearing_reminder").style.display = "none";
  } else {
    document.getElementById("total-label").innerHTML =
      "Totalsumma som betalas ut";
    document.getElementById("total").innerHTML = total.toFixed(2);
    document.getElementById("recipient_account").required = true;
    document.getElementById("recipient_account_row").style.display = "";
    document.getElementById("clearing_reminder").style.display = "";
  }
}

function disableSubmitDefault() {
  document.getElementById("submit").disabled = true;
}

window.onload = disableSubmitDefault;
