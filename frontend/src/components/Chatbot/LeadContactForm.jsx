import React, { useState } from "react";
import { Mail, Phone } from "lucide-react";
import { COUNTRY_CODES } from "../../constants/countryCodes.js";

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const PHONE_RE = /^\+?[1-9][0-9]{6,14}$/;

function normalizePhone(value) {
  const trimmed = value.trim();
  const withPlus = trimmed.startsWith("00") ? `+${trimmed.slice(2)}` : trimmed;
  if (withPlus.startsWith("+")) {
    return `+${withPlus.slice(1).replace(/\D/g, "")}`;
  }
  return withPlus.replace(/\D/g, "");
}

function buildInternationalPhone(countryCode, mobile) {
  const normalizedCountryCode = `+${countryCode.replace(/\D/g, "")}`;
  const trimmedMobile = mobile.trim();
  if (trimmedMobile.startsWith("+") || trimmedMobile.startsWith("00")) {
    return normalizePhone(trimmedMobile);
  }
  const nationalNumber = trimmedMobile.replace(/\D/g, "");
  return `${normalizedCountryCode}${nationalNumber}`;
}

export default function LeadContactForm({ onSubmit }) {
  const [values, setValues] = useState({ email: "", countryCode: "+91", mobile: "" });
  const [errors, setErrors] = useState({});
  const [submitting, setSubmitting] = useState(false);

  const validate = () => {
    const nextErrors = {};

    if (!values.email.trim()) {
      nextErrors.email = "Required";
    } else if (!EMAIL_RE.test(values.email.trim())) {
      nextErrors.email = "Invalid email";
    }

    const cleanedMobile = buildInternationalPhone(values.countryCode, values.mobile);
    if (!values.mobile.trim()) {
      nextErrors.mobile = "Required";
    } else if (!PHONE_RE.test(cleanedMobile)) {
      nextErrors.mobile = "Enter a valid international number";
    }

    return nextErrors;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const nextErrors = validate();
    setErrors(nextErrors);
    if (Object.keys(nextErrors).length > 0) return;

    setSubmitting(true);
    await onSubmit({
      email: values.email.trim(),
      country_code: values.countryCode,
      mobile: buildInternationalPhone(values.countryCode, values.mobile),
    });
    setSubmitting(false);
  };

  return (
    <div className="bg-white rounded-2xl rounded-bl-sm shadow-bubble p-4 w-full max-w-[280px] animate-slide-up border border-ifhe-gold/30">
      <p className="text-[13px] text-ifhe-900/70 font-medium mb-3">Share your contact details and our team will reach out.</p>
      <form onSubmit={handleSubmit} className="space-y-2.5" noValidate>
        <div>
          <div
            className={`flex items-center gap-2 bg-ifhe-cream/70 border rounded-xl px-3 py-2 transition ${
              errors.mobile ? "border-red-400" : "border-transparent focus-within:border-ifhe-400"
            }`}
          >
            <Phone size={15} className="text-ifhe-500 shrink-0" />
            <div className="flex items-center gap-2 w-full">
              <select
                value={values.countryCode}
                onChange={(e) => {
                  setValues((prev) => ({ ...prev, countryCode: e.target.value }));
                  setErrors((prev) => ({ ...prev, mobile: undefined }));
                }}
                className="bg-transparent text-sm outline-none text-ifhe-900 w-[104px]"
                aria-label="Country code"
              >
                {COUNTRY_CODES.map((item) => (
                  <option key={item.code} value={item.code}>
                    {item.label}
                  </option>
                ))}
              </select>
              <input
                type="tel"
                placeholder="Mobile Number"
                value={values.mobile}
                onChange={(e) => {
                  setValues((prev) => ({ ...prev, mobile: e.target.value }));
                  setErrors((prev) => ({ ...prev, mobile: undefined }));
                }}
                className="bg-transparent text-sm w-full outline-none placeholder:text-ifhe-900/40"
              />
            </div>
          </div>
          {errors.mobile && <p className="text-[11px] text-red-500 mt-0.5 ml-1">{errors.mobile}</p>}
        </div>

        <div>
          <div
            className={`flex items-center gap-2 bg-ifhe-cream/70 border rounded-xl px-3 py-2 transition ${
              errors.email ? "border-red-400" : "border-transparent focus-within:border-ifhe-400"
            }`}
          >
            <Mail size={15} className="text-ifhe-500 shrink-0" />
            <input
              type="email"
              placeholder="Email"
              value={values.email}
              onChange={(e) => {
                setValues((prev) => ({ ...prev, email: e.target.value }));
                setErrors((prev) => ({ ...prev, email: undefined }));
              }}
              className="bg-transparent text-sm w-full outline-none placeholder:text-ifhe-900/40"
            />
          </div>
          {errors.email && <p className="text-[11px] text-red-500 mt-0.5 ml-1">{errors.email}</p>}
        </div>

        <button
          type="submit"
          disabled={submitting}
          className="w-full bg-ifhe-800 hover:bg-ifhe-900 transition text-white text-sm font-semibold rounded-xl py-2.5 mt-1 disabled:opacity-60"
        >
          {submitting ? "Submitting..." : "Submit"}
        </button>
      </form>
    </div>
  );
}
