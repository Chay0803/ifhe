import React, { useEffect, useMemo, useState } from "react";
import { User, Mail, Phone, MapPin, Landmark } from "lucide-react";
import api from "../../services/api.js";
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

const FIELDS = [
  { name: "prg", label: "Program", icon: Landmark, type: "text", readOnly: false },
  { name: "name", label: "Name", icon: User, type: "text" },
  { name: "email", label: "Email", icon: Mail, type: "email" },
  { name: "mobile", label: "Mobile Number", icon: Phone, type: "tel" },
  { name: "city", label: "City", icon: MapPin, type: "text" },
  { name: "university", label: "University", icon: Landmark, type: "text", readOnly: true },
];

export default function UserDetailsForm({ onSubmit }) {
  const [values, setValues] = useState({
    prg: "",
    name: "",
    email: "",
    countryCode: "+91",
    mobile: "",
    city: "",
    university: "IFHE",
  });
  const [errors, setErrors] = useState({});
  const [submitting, setSubmitting] = useState(false);
  const [programOptions, setProgramOptions] = useState([]);
  const [loadingPrograms, setLoadingPrograms] = useState(true);

  useEffect(() => {
    let isMounted = true;

    const loadPrograms = async () => {
      setLoadingPrograms(true);
      try {
        const levels = ["undergraduate", "postgraduate", "doctoral", "certificate"];
        const results = await Promise.all(levels.map((level) => api.navigate(`programs.${level}`)));
        const options = results
          .flatMap((result) => (Array.isArray(result?.programs) ? result.programs : []))
          .map((program) => program?.name?.trim())
          .filter(Boolean);

        const uniqueSortedOptions = Array.from(new Set(options)).sort((a, b) => a.localeCompare(b));

        if (isMounted) {
          setProgramOptions(uniqueSortedOptions);
        }
      } catch {
        if (isMounted) {
          setProgramOptions([]);
        }
      } finally {
        if (isMounted) {
          setLoadingPrograms(false);
        }
      }
    };

    void loadPrograms();
    return () => {
      isMounted = false;
    };
  }, []);

  const programPlaceholder = useMemo(() => {
    if (loadingPrograms) return "Loading programs...";
    if (programOptions.length === 0) return "No programs available";
    return "Select Program";
  }, [loadingPrograms, programOptions.length]);

  const validate = () => {
    const errs = {};
    Object.entries(values).forEach(([key, val]) => {
      if (!val.trim()) errs[key] = "Required";
    });
    if (values.email && !EMAIL_RE.test(values.email.trim())) errs.email = "Invalid email";
    if (values.mobile && !PHONE_RE.test(buildInternationalPhone(values.countryCode, values.mobile))) {
      errs.mobile = "Enter a valid international number";
    }
    return errs;
  };

  const handleChange = (name, val) => {
    setValues((v) => ({ ...v, [name]: val }));
    setErrors((e) => ({ ...e, [name]: undefined }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const errs = validate();
    setErrors(errs);
    if (Object.keys(errs).length > 0) return;
    setSubmitting(true);
    const internationalMobile = buildInternationalPhone(values.countryCode, values.mobile);
    const cleanedValues = {
      prg: values.prg.trim(),
      name: values.name.trim(),
      email: values.email.trim(),
      country_code: values.countryCode,
      mobile: internationalMobile,
      city: values.city.trim(),
      university: values.university.trim(),
      // Backend currently expects phone/state, so map the new fields accordingly.
      phone: internationalMobile,
      state: values.city.trim() || "NA",
    };
    await onSubmit(cleanedValues);
    setSubmitting(false);
  };

  return (
    <div className="bg-white rounded-2xl rounded-bl-sm shadow-bubble p-4 w-full max-w-[280px] animate-slide-up">
      <p className="text-[13px] text-ifhe-900/70 font-medium mb-3">Please fill your details to get started</p>
      <form onSubmit={handleSubmit} className="space-y-2.5" noValidate>
        {FIELDS.map(({ name, label, icon: Icon, type, readOnly = false }) => (
          <div key={name}>
            <div
              className={`flex items-center gap-2 bg-ifhe-cream/70 border rounded-xl px-3 py-2 transition ${
                errors[name] ? "border-red-400" : "border-transparent focus-within:border-ifhe-400"
              }`}
            >
              <Icon size={15} className="text-ifhe-500 shrink-0" />
              {name === "prg" ? (
                <select
                  value={values.prg}
                  onChange={(e) => handleChange("prg", e.target.value)}
                  disabled={loadingPrograms || programOptions.length === 0}
                  className="bg-transparent text-sm w-full outline-none text-ifhe-900 disabled:cursor-not-allowed disabled:text-ifhe-900/50"
                >
                  <option value="">{programPlaceholder}</option>
                  {programOptions.map((programName) => (
                    <option key={programName} value={programName}>
                      {programName}
                    </option>
                  ))}
                </select>
              ) : name === "mobile" ? (
                <div className="flex items-center gap-2 w-full">
                  <select
                    value={values.countryCode}
                    onChange={(e) => handleChange("countryCode", e.target.value)}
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
                    type={type}
                    placeholder={label}
                    value={values[name]}
                    onChange={(e) => handleChange(name, e.target.value)}
                    className="bg-transparent text-sm w-full outline-none placeholder:text-ifhe-900/40"
                  />
                </div>
              ) : (
                <input
                  type={type}
                  placeholder={label}
                  value={values[name]}
                  readOnly={readOnly}
                  onChange={(e) => handleChange(name, e.target.value)}
                  className={`bg-transparent text-sm w-full outline-none placeholder:text-ifhe-900/40 ${readOnly ? "cursor-not-allowed text-ifhe-900/70" : ""}`}
                />
              )}
            </div>
            {errors[name] && <p className="text-[11px] text-red-500 mt-0.5 ml-1">{errors[name]}</p>}
          </div>
        ))}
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
