import { Route, Switch } from "react-router";
import GetProfile from "../components/admin/getProfile";
import AddDepartmentForm from "../components/department/adddepartment";
import GetDepartment from "../components/department/getDepartment";
import AddDoctorForm from "../components/doctor/addDoctor";
import GetDoctor from "../components/doctor/getDoctor";
import GetFeedBack from "../components/feedback/getFeedback";
import AddPatientForm from "../components/patient/addPatient";
import GetPatient from "../components/patient/getPatient";
import Cookies from "js-cookie";
export default function AdminRoutes() {
	return (
		<Switch>
			<Route exact path="/adminLogin">
				<AddDepartmentForm />
			</Route>
			<Route exact path="/adminLogin/deplist">
				<GetDepartment />
			</Route>
			<Route exact path="/adminLogin/doctorList">
				<GetDoctor />
			</Route>
			<Route exact path="/adminLogin/addDoctor">
				<AddDoctorForm />
			</Route>
			<Route exact path="/adminLogin/patientList">
				<GetPatient />
			</Route>
			<Route exact path="/adminLogin/addPatient">
				<AddPatientForm />
			</Route>
			<Route exact path="/adminLogin/getFeedback">
				<GetFeedBack />
			</Route>
			<Route exact path="/adminLogin/getProfile">
				<GetProfile id={Cookies.get("user_id")} />
			</Route>
			<Route>
				<h1>Error 404!! Page Not Found</h1>
			</Route>
		</Switch>
	);
}
