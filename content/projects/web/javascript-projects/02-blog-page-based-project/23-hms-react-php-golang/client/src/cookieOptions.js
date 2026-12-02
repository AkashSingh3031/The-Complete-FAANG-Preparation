// Attributes for the login cookies.
// `secure` keeps them off plain-HTTP connections once the app is served over
// HTTPS. It stays off on http:// so the local demo keeps working in browsers
// that refuse Secure cookies there. `sameSite` stops other sites from sending them.
const cookieOptions = {
	secure: window.location.protocol === "https:",
	sameSite: "strict",
};

export default cookieOptions;
