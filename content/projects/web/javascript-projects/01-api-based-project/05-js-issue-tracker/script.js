document.getElementById('issueInputForm').addEventListener('submit', saveIssue);

function fetchIssues () {
    var issues = JSON.parse(localStorage.getItem('issues')) || [];
    var issuesList = document.getElementById('issuesList');
    
    issuesList.innerHTML = '';
    
    for (var i = 0; i < issues.length; i++) {
      var id = issues[i].id;
      var desc = issues[i].description;
      var severity = issues[i].severity;
      var assignedTo = issues[i].assignedTo;
      var status = issues[i].status;
      
      // The values were typed by the user, so they are set with textContent
      // and never parsed as HTML.
      var well = document.createElement('div');
      well.className = 'well';
      well.innerHTML = '<div class="labid"> <p><span class="label label-info"></span></p>'+
                       '<h6></h6> </div>'+
                       '<h3></h3>'+
                       '<p><span class="glyphicon glyphicon-time"></span> <span class="issue-severity"></span> '+
                       '<span class="glyphicon glyphicon-user"></span> <span class="issue-assignee"></span></p>'+
                       '<a href="#" id="closebtn" class="btn btn-warning"><i class="far fa-times-circle"></i> Close</a> '+
                       '<a href="#" id="delbtn" class="btn btn-danger"><i class="fas fa-trash"></i> Delete</a>';
      well.querySelector('.label').textContent = status;
      well.querySelector('h6').textContent = 'Issue ID: ' + id;
      well.querySelector('h3').textContent = desc;
      well.querySelector('.issue-severity').textContent = severity;
      well.querySelector('.issue-assignee').textContent = assignedTo;
      well.querySelector('.btn-warning').addEventListener('click', setStatusClosed.bind(null, id));
      well.querySelector('.btn-danger').addEventListener('click', deleteIssue.bind(null, id));
      issuesList.appendChild(well);
    }
}


function saveIssue(e) {
    var issueId = chance.guid();
    var issueDesc = document.getElementById('issueDescInput').value;
    var issueSeverity = document.getElementById('issueSeverityInput').value;
    var issueAssignedTo = document.getElementById('issueAssignedToInput').value;
    var issueStatus = 'Open';
    var issue = {
      id: issueId,
      description: issueDesc,
      severity: issueSeverity,
      assignedTo: issueAssignedTo,
      status: issueStatus
    }
    
    if (localStorage.getItem('issues') === null) {
      var issues = [];
      issues.push(issue);
      localStorage.setItem('issues', JSON.stringify(issues));
    } else {
      var issues = JSON.parse(localStorage.getItem('issues'));
      issues.push(issue);
      localStorage.setItem('issues', JSON.stringify(issues));
    }
    
    document.getElementById('issueInputForm').reset();
    fetchIssues();
    e.preventDefault(); 
}

// close status
function setStatusClosed(id) {
  var issues = JSON.parse(localStorage.getItem('issues'));
  let issue = issues.find(issue => issue.id == id);
  if (issue) {
      issue.status = "Closed";
  }
  localStorage.setItem('issues', JSON.stringify(issues));
  fetchIssues();
}

// delete issue
function deleteIssue(id) {
  var issues = JSON.parse(localStorage.getItem('issues'));
  issues = issues.filter(issue => issue.id != id);
  localStorage.setItem('issues', JSON.stringify(issues));
  fetchIssues();
}

//clear all issues
// function clearall () {
//   var issues = JSON.parse(localStorage.getItem('issues'));
//   issues=[];
//   localStorage.setItem('issues', JSON.stringify(issues));
//   fetchIssues();  
// }

// Work in progress 